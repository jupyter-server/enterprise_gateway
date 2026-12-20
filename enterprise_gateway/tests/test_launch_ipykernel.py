# Copyright (c) Jupyter Development Team.
# Distributed under the terms of the Modified BSD License.
"""Tests for the Spark session variables of the Python kernel launcher.

pyspark isn't a test dependency, so a minimal stand-in takes its place.  Like
PySpark since 3.3, its session has no ``_wrapped`` attribute (SPARK-38121).
"""

import importlib.util
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import patch

LAUNCHER = (
    Path(__file__).resolve().parents[2]
    / "etc"
    / "kernel-launchers"
    / "python"
    / "scripts"
    / "launch_ipykernel.py"
)


class FakeSparkSession:
    """The parts of a SparkSession the launcher uses."""

    def __init__(self):
        self.sparkContext = object()

    def sql(self, query):
        return f"session: {query}"

    def stop(self):
        pass


class FakeSQLContext:
    """The parts of a pyspark.sql.SQLContext the tests use."""

    def __init__(self, spark_context, spark_session=None):
        self.sparkContext = spark_context
        self.sparkSession = spark_session

    def sql(self, query):
        return self.sparkSession.sql(query)


def _fake_pyspark(session):
    sql = types.ModuleType("pyspark.sql")
    sql.SparkSession = types.SimpleNamespace(
        builder=types.SimpleNamespace(getOrCreate=lambda: session)
    )
    sql.SQLContext = FakeSQLContext
    pyspark = types.ModuleType("pyspark")
    pyspark.sql = sql
    return {"pyspark": pyspark, "pyspark.sql": sql}


def _load_launcher():
    spec = importlib.util.spec_from_file_location("launch_ipykernel", LAUNCHER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TestSparkSessionVariables(unittest.TestCase):
    def setUp(self):
        self.session = FakeSparkSession()
        self.namespace = {}
        launcher = _load_launcher()
        with patch.dict(sys.modules, _fake_pyspark(self.session)), patch("atexit.register"):
            launcher.initialize_namespace(self.namespace, cluster_type="spark")
            # any use of a placeholder waits for the session, and raises if it failed
            self.waited = self.namespace["spark"].sql("select 1")

    def test_placeholder_forwards_to_session(self):
        self.assertEqual(self.waited, "session: select 1")

    def test_session_variables(self):
        self.assertIs(self.namespace["spark"], self.session)
        self.assertIs(self.namespace["sc"], self.session.sparkContext)
        self.assertEqual(self.namespace["sql"]("select 2"), "session: select 2")

    def test_sql_context_uses_the_session(self):
        sql_context = self.namespace["sqlContext"]
        self.assertIsInstance(sql_context, FakeSQLContext)
        self.assertIs(sql_context.sparkSession, self.session)
        self.assertIs(sql_context.sparkContext, self.session.sparkContext)
        self.assertIs(self.namespace["sqlCtx"], sql_context)
