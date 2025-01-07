from db_handler.models import async_session
from db_handler.models import User, Product, Admin
from sqlalchemy import select
from sqlalchemy import func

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

async def get_col_users():

    async with async_session() as session:
        result = await session.execute(select(func.count(User.id)))
        col = result.scalar()  

    return col

async def get_admins():
    adminList = []
    async with async_session() as session:
        result = await session.execute(select(Admin))
        admins = result.scalars().all() 

        for admin in admins:
            adminList.append(f"ID: {admin.id}, TG_ID: {admin.tg_id}, ROLE: {admin.role}")
    
    return adminList

async def get_adminsIDS():
    adminList = []
    async with async_session() as session:
        result = await session.execute(select(Admin))
        admins = result.scalars().all() 

        for admin in admins:
            adminList.append(admin.tg_id)
    
    return adminList

async def add_admin_id(tg_id: int, role: str):
    async with async_session() as session:
        async with session.begin():
            new_admin = Admin(tg_id=tg_id, role=role)
            session.add(new_admin)
        await session.commit()


async def add_admin(tgId, role):

    async with async_session() as session:
        user = await session.scalar(select(Admin).where(Admin.tg_id == tgId))

        if not user:
            session.add(User(tg_id=tgId,role=role))
            print(f"New ADMIN! USERNAME: {tgId}")
            await session.commit()
