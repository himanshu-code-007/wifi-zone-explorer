"""Single source of truth for the rules. Task 3's data contract must mirror these values."""

SIGNAL_COUNT = 7
SIGNAL_COLUMNS = tuple(f"signal_{i}" for i in range(1, SIGNAL_COUNT + 1))
ROOM_COLUMN = "room"

# Readings are whole numbers in dBm. Verify against the dataset's real min/max
# before the contract is frozen (the UCI data sits roughly between -100 and -10).
MIN_DBM = -120
MAX_DBM = 0

VALID_ROOMS = (1, 2, 3, 4)
