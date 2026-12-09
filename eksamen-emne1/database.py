import mysql.connector

from models import Pet, Room, Stay


class Database:
    """All database access for the animal hotel. Every query is parameterized."""

    def __init__(self, config):
        self.config = config

    def _connect(self):
        return mysql.connector.connect(**self.config)

    def get_stays(self):
        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT s.stay_id, s.pet_id, p.name, o.name, "
                    "s.room_id, r.room_number, s.check_in, s.check_out "
                    "FROM stays s "
                    "JOIN pets p ON s.pet_id = p.pet_id "
                    "JOIN owners o ON p.owner_id = o.owner_id "
                    "JOIN rooms r ON s.room_id = r.room_id "
                    "ORDER BY s.check_in, s.stay_id"
                )
                rows = cursor.fetchall()
        return [Stay(*row) for row in rows]

    def get_pets(self):
        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT p.pet_id, p.name, o.name "
                    "FROM pets p JOIN owners o ON p.owner_id = o.owner_id "
                    "ORDER BY p.name"
                )
                rows = cursor.fetchall()
        return [Pet(*row) for row in rows]

    def get_rooms(self):
        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT room_id, room_number, room_type "
                    "FROM rooms ORDER BY room_number"
                )
                rows = cursor.fetchall()
        return [Room(*row) for row in rows]


    def get_stay(self, stay_id):
        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT s.stay_id, s.pet_id, p.name, o.name, "
                    "s.room_id, r.room_number, s.check_in, s.check_out "
                    "FROM stays s "
                    "JOIN pets p ON s.pet_id = p.pet_id "
                    "JOIN owners o ON p.owner_id = o.owner_id "
                    "JOIN rooms r ON s.room_id = r.room_id "
                    "WHERE s.stay_id = %s",
                    (stay_id,),
                )
                row = cursor.fetchone()
        if row is None:
            return None
        return Stay(*row)

    def pet_exists(self, pet_id):
        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT COUNT(*) FROM pets WHERE pet_id = %s", (pet_id,)
                )
                return cursor.fetchone()[0] > 0

    def room_exists(self, room_id):
        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT COUNT(*) FROM rooms WHERE room_id = %s", (room_id,)
                )
                return cursor.fetchone()[0] > 0

    def has_overlap(self, room_id, check_in, check_out, exclude_stay_id=0):
        """True if another stay uses the room on any day in [check_in, check_out].
        Both end days count as occupied. exclude_stay_id skips the stay being
        edited (0 matches nothing, because AUTO_INCREMENT ids start at 1)."""
        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT COUNT(*) FROM stays "
                    "WHERE room_id = %s AND check_in <= %s AND check_out >= %s "
                    "AND stay_id <> %s",
                    (room_id, check_out, check_in, exclude_stay_id),
                )
                return cursor.fetchone()[0] > 0

    def insert_stay(self, pet_id, room_id, check_in, check_out):
        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO stays (pet_id, room_id, check_in, check_out) "
                    "VALUES (%s, %s, %s, %s)",
                    (pet_id, room_id, check_in, check_out),
                )
            connection.commit()

    def update_stay(self, stay_id, pet_id, room_id, check_in, check_out):
        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "UPDATE stays SET pet_id = %s, room_id = %s, "
                    "check_in = %s, check_out = %s WHERE stay_id = %s",
                    (pet_id, room_id, check_in, check_out, stay_id),
                )
            connection.commit()

    def delete_stay(self, stay_id):
        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "DELETE FROM stays WHERE stay_id = %s", (stay_id,)
                )
            connection.commit()
