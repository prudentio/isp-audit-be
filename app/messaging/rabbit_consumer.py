import json
import pika
import logging
import asyncio

from app.infrastructure.config import settings
from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession

from app.models.application_audit import AuditLogs
from app.models.application_log import ApplicationLogs
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine(settings.DATABASE_SYNC_URL)

SessionLocalSync = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)

logger = logging.getLogger(__name__)
def get_connection():
    connection = pika.BlockingConnection(
        pika.URLParameters(settings.RABBITMQ_URL)
    )
    channel = connection.channel()
    return connection, channel

def callback_audit(ch, method, properties, body):
    db = SessionLocalSync()
    try:
        data = json.loads(body)

        audit = AuditLogs(
            service_name=data["service"],
            module=data.get("module"),
            action=data["action"],
            description=data["description"],
            created_by=data.get("metadata", {}).get("username", "system"),
            metadata_json=data.get("metadata"),
        )

        db.add(audit)
        db.commit()

        print("AUDIT SAVED:", data)

    except Exception as e:
        db.rollback()
        logger.error(f"audit consume error: {e}")

    finally:
        db.close()

def callback_log(ch, method, properties, body):
    db = SessionLocalSync()
    try:
        data = json.loads(body)

        log = ApplicationLogs(
            service_name=data["service"],
            level=data["level"],
            message=data["message"],
            endpoint=data.get("endpoint"),
            method=data.get("method"),
            metadata_json=data.get("metadata"),
        )

        db.add(log)
        db.commit()

        print("LOG SAVED:", data)

    except Exception as e:
        db.rollback()
        logger.error(f"log consume error: {e}")

    finally:
        db.close()

def start_consumer():
    connection, channel = get_connection()

    channel.queue_declare(queue="audit.events", durable=True)
    channel.queue_declare(queue="log.events", durable=True)

    channel.basic_consume(
        queue="audit.events",
        on_message_callback=callback_audit,
        auto_ack=True
    )

    channel.basic_consume(
        queue="log.events",
        on_message_callback=callback_log,
        auto_ack=True
    )

    channel.start_consuming()