from profilePayment_handlers import app
import uvicorn
import asyncio
import signal
import sys
import os

async def shutdown():
    """Функция завершения сервера"""
    print("🛑 Завершаем сервер...")
    await asyncio.sleep(1)
    print("✅ Сервер успешно завершён!")

def handle_exit(*args):
    """Обработчик выхода (SIGINT/SIGTERM)"""
    asyncio.create_task(shutdown())

def run():
    """Запуск сервера с учетом ОС"""
    print("🚀 Сервер запущен! Доступен на http://0.0.0.0:8000")

    # Проверяем ОС
    if sys.platform == "win32":
        # Windows не поддерживает add_signal_handler, поэтому просто запускаем uvicorn.run
        uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
    else:
        # На Linux/macOS можно добавить обработчики сигналов
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

        for sig in (signal.SIGINT, signal.SIGTERM):
            loop.add_signal_handler(sig, handle_exit)

        config = uvicorn.Config(app, host="0.0.0.0", port=8000, log_level="info")
        server = uvicorn.Server(config)

        try:
            loop.run_until_complete(server.serve())
        except (KeyboardInterrupt, SystemExit):
            print("🛑 Сервер остановлен вручную.")

if __name__ == "__main__":
    run()