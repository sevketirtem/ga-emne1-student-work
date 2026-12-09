class Stay:
    """One row in the stay list (a stay joined with its pet, owner and room)."""

    def __init__(self, stay_id, pet_id, pet_name, owner_name,
                 room_id, room_number, check_in, check_out):
        self.stay_id = int(stay_id)
        self.pet_id = int(pet_id)
        self.pet_name = pet_name
        self.owner_name = owner_name
        self.room_id = int(room_id)
        self.room_number = room_number
        self.check_in = check_in
        self.check_out = check_out


class Pet:
    """A pet with its owner's name (used in the dropdown in the form)."""

    def __init__(self, pet_id, name, owner_name):
        self.pet_id = int(pet_id)
        self.name = name
        self.owner_name = owner_name


class Room:
    """A room (used in the dropdown in the form)."""

    def __init__(self, room_id, room_number, room_type):
        self.room_id = int(room_id)
        self.room_number = room_number
        self.room_type = room_type
