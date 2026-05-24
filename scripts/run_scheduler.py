"""启动定时任务调度器脚本"""

import asyncio
from app.scheduler.scheduler import init_scheduler
from app.utils.logger import setup_logging


async def main():
    """主函数"""
    setup_logging()

    scheduler = init_scheduler()
    scheduler.start()

    print("Scheduler started. Press Ctrl+C to exit.")

    try:
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        print("\nShutting down scheduler...")
        scheduler.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
