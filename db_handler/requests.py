from db_handler.models import async_session
from db_handler.models import User, Product, Admin
from sqlalchemy import select

async def add_user(tgId, tgUsername):
    async with async_session() as session:
        user = await session.scalar(select(User).where(User.tg_id == tgId, User.tg_username == tgUsername))
        if not user:
            print(f"New user! USERNAME: {tgUsername}")
            session.add(User(tg_id=tgId,tg_username=tgUsername))
            await session.commit()

async def get_all_users():
    usersList = []
    async with async_session() as session:
        result = await session.execute(select(User))
        users = result.scalars().all() 

        for user in users:
            usersList.append(f"ID: {user.id}, TG ID: {user.tg_id}, Username: {user.tg_username}, Registered At: {user.created_at}")
    
    return usersList

async def get_admins():
    adminList = []
    async with async_session() as session:
        result = await session.execute(select(Admin))
        admins = result.scalars().all() 

        for admin in admins:
            adminList.append(f"ID: {admin.id}, TG_ID: {admin.tg_id}, ROLE: {admin.role}")
    
    return adminList