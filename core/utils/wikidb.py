import pymysql
from pywikibot import config as _config


class Database:
    """A class for interacting with a database.

    Attributes:
        _connection (pymysql.connections.Connection): A connection to the database.
        _query (str): The current SQL query.
        result (list): The result of the last executed query.
    """

    def __init__(self):
        """Initializes the Database with the connection and query attributes set to None, and result set to an empty list."""
        super().__init__()
        self._connection = None
        self._query = ""
        self.result = []

    @property
    def connection(self):
        """Returns the current connection to the database. If none exists, a new connection is established and returned.

        Returns:
            pymysql.connections.Connection: A connection to the database.
        """

        if self._connection is not None:
            return self._connection
        else:
            return pymysql.connect(
                host=_config.db_hostname_format.format("arwiki"),
                read_default_file=_config.db_connect_file,
                db=_config.db_name_format.format("arwiki"),
                charset='utf8mb4',
                port=_config.db_port,
                cursorclass=pymysql.cursors.DictCursor,
            )

    @property
    def query(self):
        """Returns the current SQL query.

        Returns:
            str: The current SQL query.
        """
        return self._query

    @query.setter
    def query(self, value):
        """Sets the current SQL query and replaces placeholders with the appropriate values.

        Args:
            value (str): The new SQL query.
        """
        self._query = value

    def get_content_from_database(self):
        """Executes the current SQL query and stores the result in the `result` attribute.

        Retries once with a fresh connection when MySQL drops the connection
        (2006 server has gone away / 2013 lost connection during query), and
        closes the connection that was actually used.

        Raises:
            pymysql.err.OperationalError: If a connection to the database cannot be established.
        """
        for attempt in (1, 2):
            connection = self.connection
            try:
                # Create a cursor page
                with connection.cursor() as cursor:
                    # Execute the SELECT statement
                    cursor.execute(self._query)
                    # Fetch all the rows of the result
                    self.result = cursor.fetchall()
                return
            except pymysql.err.OperationalError:
                self._connection = None
                if attempt == 2:
                    raise
            finally:
                connection.close()
                self._connection = None

    @connection.setter
    def connection(self, value):
        """Sets the current connection to the database.

        Args:
            value (pymysql.connections.Connection): The new connection to the database.
        """
        self._connection = value
