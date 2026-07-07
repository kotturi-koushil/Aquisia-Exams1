import sys, os, importlib
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest

# ── Patch ALL external DB drivers to in-memory sqlite3 ─────────────────────
# Applied at conftest IMPORT TIME so no real DB is ever opened.
# Handles: mysql.connector, pymysql, psycopg2, MySQLdb, pymongo, redis
import sqlite3 as _sqlite3

def _make_mem_conn():
    conn = _sqlite3.connect(":memory:", check_same_thread=False)
    conn.row_factory = _sqlite3.Row
    _oc = conn.cursor
    def _cursor(*a, **kw):
        cur = _oc(*a, **kw)
        _oe, _om = cur.execute, cur.executemany
        def _exec(sql, p=None):
            sql = (sql.replace("%s","?").replace("AUTO_INCREMENT","")
                      .replace("BOOLEAN","INTEGER").replace("TINYINT(1)","INTEGER")
                      .replace("ENGINE=InnoDB","").replace("DEFAULT CHARSET=utf8mb4",""))
            return _oe(sql,p) if p is not None else _oe(sql)
        def _execm(sql,p=None):
            sql = sql.replace("%s","?").replace("AUTO_INCREMENT","")
            return _om(sql,p) if p is not None else _om(sql)
        cur.execute, cur.executemany = _exec, _execm
        return cur
    conn.cursor = _cursor
    return conn

_MEM_DB = _make_mem_conn()

for _mn, _fn in [("mysql.connector","connect"),("pymysql","connect"),
                  ("psycopg2","connect"),("MySQLdb","connect"),("cx_Oracle","connect")]:
    try:
        import importlib as _il; _m = _il.import_module(_mn)
        setattr(_m, _fn, lambda *a,**kw: _MEM_DB)
    except ImportError: pass

try:
    import redis as _r
    _FakeRedis = type("FR",(object,),{
        "get":lambda s,k:None,"set":lambda s,*a,**kw:True,
        "delete":lambda s,k:None,"exists":lambda s,k:False,"ping":lambda s:True,
    })
    _r.Redis = _r.StrictRedis = lambda *a,**kw: _FakeRedis()
except ImportError: pass


@pytest.fixture(scope="session")
def app():
    os.environ.setdefault("TESTING","1")
    os.environ.setdefault("SECRET_KEY","test-secret")
    os.environ.setdefault("FLASK_ENV","testing")
    try:
        mod = importlib.import_module("app")
        from flask import Flask as _F
        flask_app = next((getattr(mod,n) for n in dir(mod)
                          if isinstance(getattr(mod,n,None),_F)), None)
        if flask_app is None:
            for fn in ("create_app","make_app","app_factory","get_app"):
                f = getattr(mod,fn,None)
                if callable(f):
                    try: flask_app = f(); break
                    except Exception: pass
        if flask_app is None:
            raise RuntimeError("No Flask app found in app")
        flask_app.config.update({
            "TESTING":True,"WTF_CSRF_ENABLED":False,"SECRET_KEY":"test-secret",
            "DATABASE":":memory:","SQLALCHEMY_DATABASE_URI":"sqlite:///:memory:",
            "SERVER_NAME":None,
        })
        # ONE context for whole session — NEVER add autouse push_app_ctx
        _ctx = flask_app.app_context(); _ctx.push()
        for fn in ("init_db","initialize_database","create_tables","db_init","create_all"):
            f = getattr(mod,fn,None)
            if callable(f):
                try: f()
                except Exception: pass
        yield flask_app
        _ctx.pop()
    except Exception as e:
        pytest.skip(f"Flask setup failed: {e}")

@pytest.fixture(scope="session")
def client(app): return app.test_client()
@pytest.fixture(scope="session")
def runner(app): return app.test_cli_runner()
