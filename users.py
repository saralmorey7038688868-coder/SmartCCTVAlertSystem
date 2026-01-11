active_users = []

def register_user(mobile):
    if mobile not in active_users:
        active_users.append(mobile)

def get_users():
    return active_users
