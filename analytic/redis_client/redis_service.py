import threading
from typing import Callable
import redis
from redis.exceptions import ResponseError

r = redis.Redis(host="redis", port=6379, decode_responses=True)


def ensure_group(stream_key: str, group_name: str):
  try:
    r.xgroup_create(name=stream_key, groupname=group_name, id="0", mkstream=True)
  except ResponseError as e:
    if "BUSYGROUP" not in str(e):
      raise


def consume_stream(
    stream_key: str,
    group_name: str,
    consumer_name: str,
    handler: Callable[[dict], None],
    stop_event: threading.Event,
):
  ensure_group(stream_key, group_name)

  while not stop_event.is_set():
    try:
      messages = r.xreadgroup(
          groupname=group_name,
          consumername=consumer_name,
          streams={stream_key: ">"},
          count=10,
          block=5000,
      )
    except redis.exceptions.TimeoutError:
      continue
    for _, event_list in messages:
      for message_id, data in event_list:
        try:
          handler(data)
          r.xack(stream_key, group_name, message_id)
        except Exception as e:
          print(f"[{stream_key}] Error ({message_id}): {e}")