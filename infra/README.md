# Infra

`docker-compose.yml` starts a Mosquitto MQTT broker for running the services as separate
processes:

```sh
docker compose -f infra/docker-compose.yml up
```

The broker configuration is for development only: it has no authentication or TLS.
Deployment of the services themselves is planned.
