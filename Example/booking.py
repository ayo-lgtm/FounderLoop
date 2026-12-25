"""A fictional studio with one seat per time. No persistence or network."""
def reserve(slot, occupied):
    if slot not in ('10 AM','11 AM'): return 'Unavailable'
    if slot in occupied: return 'Already booked'
    occupied.add(slot)
    return 'Confirmed'
