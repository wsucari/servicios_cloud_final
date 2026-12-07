FROM inudi-matriculas-api:0.6.1
USER root
RUN apt-get update && apt-get install -y --no-install-recommends iproute2
COPY agente.py /opt/cuotas/agente.py
ENTRYPOINT ["python", "-B", "/opt/cuotas/agente.py"]
