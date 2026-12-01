"""Local development stack: embedded MQTT broker, controller, API and a simulated unit."""

from amqtt.broker import Broker


def broker(port: int) -> Broker:
    """An in-process MQTT broker for development and tests. Not for production use."""
    return Broker(
        {
            "listeners": {"default": {"type": "tcp", "bind": f"127.0.0.1:{port}"}},
            "plugins": {
                "amqtt.plugins.authentication.AnonymousAuthPlugin": {"allow_anonymous": True},
            },
        }
    )
