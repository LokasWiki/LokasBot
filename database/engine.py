import configparser
import os

from sqlalchemy import create_engine

home_path = os.path.expanduser("~")

""""
config.ini example

[mysql]
username=your_username
password=your_password
host=your_host
port=your_port
database=your_database
[ai_api]
key = my_key
url= ai_flask_url
"""

config_path = os.path.join(home_path, 'config.ini')


def make_engine(url: str, echo: bool = False, pool_recycle: int = 1800):
    """Create the database engine with dead-connection protection.

    ``pool_pre_ping`` tests a pooled connection before using it, so MySQL
    "server has gone away" errors are recovered transparently instead of
    failing the task with ``OperationalError`` / ``PendingRollbackError``;
    ``pool_recycle`` recycles connections older than 30 minutes.
    """
    return create_engine(
        url,
        echo=echo,
        pool_pre_ping=True,
        pool_recycle=pool_recycle,
    )


def load_engine(path: str = config_path):
    """Build the MySQL engine from ``config.ini`` (``None`` if not configured)."""
    config = configparser.ConfigParser()
    config.read(path)
    if not config.has_section('mysql'):
        return None

    username = config.get('mysql', 'username')
    password = config.get('mysql', 'password')
    host = config.get('mysql', 'host')
    port = config.get('mysql', 'port')
    database = config.get('mysql', 'database')

    return make_engine(
        f'mysql+pymysql://{username}:{password}@{host}:{port}/{database}'
    )


# Create the database engine
engine = load_engine()
