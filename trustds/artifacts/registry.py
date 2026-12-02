"""Transactional immutable payloads with separately mutable validation state."""

import hashlib
import json
import uuid
import time
from sqlalchemy import text
from trustds.database.migrations import migrate
from datetime import datetime, timezone
import networkx as nx
from sqlalchemy import (
    create_engine,
    Column,
    String,
    Integer,
    Text,
    ForeignKey,
    event,
    select,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Session


def canonical(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), allow_nan=False, default=str
    )


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


class Base(DeclarativeBase):
    pass


class Record(Base):
    __tablename__ = "records"
    id = Column(String, primary_key=True)
    kind = Column(String, index=True, nullable=False)
    payload = Column(Text, nullable=False)


class Artifact(Base):
    __tablename__ = "artifacts"
    id = Column(String, primary_key=True)
    run_id = Column(String, ForeignKey("records.id"), index=True, nullable=False)
    name = Column(String, nullable=False)
    version = Column(Integer, nullable=False)
    status = Column(String, nullable=False)
    payload = Column(Text, nullable=False)
    meta = Column(Text, nullable=False)
    __table_args__ = (UniqueConstraint("run_id", "name", "version"),)


class Edge(Base):
    __tablename__ = "dependencies"
    parent = Column(String, ForeignKey("artifacts.id"), primary_key=True)
    child = Column(String, ForeignKey("artifacts.id"), primary_key=True)


class Audit(Base):
    __tablename__ = "audit"
    id = Column(Integer, primary_key=True, autoincrement=True)
    run_id = Column(String, ForeignKey("records.id"), index=True)
    kind = Column(String, nullable=False)
    payload = Column(Text, nullable=False)


class Registry:
    def __init__(self, root):
        self.engine = create_engine(
            f"sqlite:///{root / 'trustds.db'}",
            connect_args={"check_same_thread": False, "timeout": 30},
        )

        @event.listens_for(self.engine, "connect")
        def configure(conn, _):
            conn.execute("PRAGMA foreign_keys=ON")
            conn.execute("PRAGMA journal_mode=WAL")

        Base.metadata.create_all(self.engine)
        self.schema_version = migrate(self.engine)

    def put(self, kind, payload, key=None):
        key = key or uuid.uuid4().hex
        with Session(self.engine) as s, s.begin():
            row = s.get(Record, key)
            if row:
                row.payload = canonical(payload)
            else:
                s.add(Record(id=key, kind=kind, payload=canonical(payload)))
        return key

    def get(self, key, kind=None):
        with Session(self.engine) as s:
            r = s.get(Record, key)
            if not r or (kind and r.kind != kind):
                raise KeyError(key)
            return json.loads(r.payload)

    def list(self, kind):
        with Session(self.engine) as s:
            return [
                {"id": r.id, **json.loads(r.payload)}
                for r in s.scalars(select(Record).where(Record.kind == kind))
            ]

    def log(self, run_id, kind, data):
        with Session(self.engine) as s, s.begin():
            s.add(
                Audit(
                    run_id=run_id,
                    kind=kind,
                    payload=canonical(
                        {"timestamp": datetime.now(timezone.utc).isoformat(), **data}
                    ),
                )
            )

    def logs(self, run_id, kind=None):
        with Session(self.engine) as s:
            q = select(Audit).where(Audit.run_id == run_id).order_by(Audit.id)
            if kind:
                q = q.where(Audit.kind == kind)
            return [{"kind": r.kind, **json.loads(r.payload)} for r in s.scalars(q)]

    def register(
        self,
        run_id,
        name,
        payload,
        inputs,
        agent,
        parameters=None,
        columns=None,
        scope="all",
    ):
        with Session(self.engine) as s, s.begin():
            previous = s.scalar(
                select(Artifact)
                .where(Artifact.run_id == run_id, Artifact.name == name)
                .order_by(Artifact.version.desc())
            )
            parents = [s.get(Artifact, i) for i in inputs]
            if any(p is None or p.run_id != run_id for p in parents):
                raise ValueError("Invalid dependency")
            version = previous.version + 1 if previous else 1
            aid = uuid.uuid4().hex
            meta = dict(
                artifact_id=aid,
                artifact_type=name.split(":")[0],
                run_id=run_id,
                producer_agent=agent,
                producer_operation=name,
                version=version,
                input_artifact_ids=inputs,
                input_artifact_versions=[p.version for p in parents],
                input_columns=columns or [],
                row_dependency_scope=scope,
                operation_parameters=parameters or {},
                content_hash=digest(payload),
                storage_reference=f"sqlite:artifacts/{aid}",
                created_at=datetime.now(timezone.utc).isoformat(),
                supersedes=previous.id if previous else None,
            )
            if previous:
                previous.status = "superseded"
            s.add(
                Artifact(
                    id=aid,
                    run_id=run_id,
                    name=name,
                    version=version,
                    status="pending",
                    payload=canonical(payload),
                    meta=canonical(meta),
                )
            )
            s.flush()
            for p in parents:
                s.add(Edge(parent=p.id, child=aid))
        return self.artifact(aid)

    def artifact(self, aid):
        with Session(self.engine) as s:
            a = s.get(Artifact, aid)
            if not a:
                raise KeyError(aid)
            return {
                **json.loads(a.meta),
                "name": a.name,
                "validation_status": a.status,
                "payload": json.loads(a.payload),
            }

    def artifacts(self, run_id, current=False):
        with Session(self.engine) as s:
            rows = s.scalars(
                select(Artifact)
                .where(Artifact.run_id == run_id)
                .order_by(Artifact.version)
            ).all()
            all_ = [
                {
                    **json.loads(a.meta),
                    "name": a.name,
                    "validation_status": a.status,
                    "payload": json.loads(a.payload),
                }
                for a in rows
            ]
        if not current:
            return all_
        latest = {}
        for a in all_:
            latest[a["name"]] = a
        return list(latest.values())

    def latest(self, run_id):
        return {a["name"]: a for a in self.artifacts(run_id, True)}

    def status(self, aid, status):
        with Session(self.engine) as s, s.begin():
            a = s.get(Artifact, aid)
            if not a:
                raise KeyError(aid)
            a.status = status

    def graph(self, run_id, current=True):
        graph = nx.DiGraph()
        arts = self.artifacts(run_id, current)
        for a in arts:
            graph.add_node(
                a["artifact_id"],
                name=a["name"],
                version=a["version"],
                status=a["validation_status"],
            )
        for a in arts:
            for p in a["input_artifact_ids"]:
                if p in graph:
                    graph.add_edge(p, a["artifact_id"])
        if not nx.is_directed_acyclic_graph(graph):
            raise ValueError("Dependency cycle")
        return graph

    def add_edge(self, parent, child):
        a, b = self.artifact(parent), self.artifact(child)
        if a["run_id"] != b["run_id"]:
            raise ValueError("Cross-run edge")
        g = self.graph(a["run_id"], False)
        g.add_edge(parent, child)
        if not nx.is_directed_acyclic_graph(g):
            raise ValueError("Dependency cycle")
        # Edges must agree with immutable producer metadata.
        if parent not in b["input_artifact_ids"]:
            raise ValueError("Dependency not declared by producer")

    def checkpoint(self, run_id, name, artifact_id, state):
        with self.engine.begin() as conn:
            conn.execute(
                text(
                    "INSERT INTO operation_checkpoints(run_id,name,artifact_id,state,updated_at) VALUES (:run,:name,:artifact,:state,:now) ON CONFLICT(run_id,name) DO UPDATE SET artifact_id=excluded.artifact_id,state=excluded.state,updated_at=excluded.updated_at"
                ),
                {
                    "run": run_id,
                    "name": name,
                    "artifact": artifact_id,
                    "state": state,
                    "now": time.time(),
                },
            )

    def checkpoints(self, run_id):
        with self.engine.connect() as conn:
            return [
                dict(r)
                for r in conn.execute(
                    text("SELECT * FROM operation_checkpoints WHERE run_id=:run"),
                    {"run": run_id},
                ).mappings()
            ]
