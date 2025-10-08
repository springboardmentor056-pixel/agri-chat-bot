from database import init_db, User

init_db()

admin_username = "admin"
admin_password = "admin123"

existing_admin = User.get_by_username(admin_username)
if existing_admin:
    print("Admin user already exists.")
else:
    User.create(admin_username, admin_password, is_admin=1)
    print(f"Admin user created!\nUsername: {admin_username}\nPassword: {admin_password}")
