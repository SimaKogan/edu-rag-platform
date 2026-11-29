"""События в Kafka (опционально). Только псевдонимы, без персональных данных."""
import json, logging, uuid
from datetime import datetime, timezone
from . import config

log = logging.getLogger("events")
_producer = None


async def publish(topic, payload):
    global _producer
    payload = {"event_id": str(uuid.uuid4()), "ts": datetime.now(timezone.utc).isoformat(), **payload}
    if not config.KAFKA:
        log.info("event %s %s", topic, payload)
        return
    try:
        if _producer is None:
            from aiokafka import AIOKafkaProducer
            _producer = AIOKafkaProducer(bootstrap_servers=config.KAFKA)
            await _producer.start()
        # ключ = student_ref: события одного ученика идут в одну партицию, порядок сохраняется
        await _producer.send_and_wait(topic, json.dumps(payload).encode(),
                                      key=payload["student_ref"].encode())
    except Exception as e:  # события не должны ронять основной запрос
        log.warning("kafka publish failed: %s", e)
