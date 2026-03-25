# The Mandalorian - Sistema de Alquiler de Capítulos
# TRABAJO PRACTICO 2 - NSQL

Aplicación web para alquilar capítulos de The Mandalorian (Temporadas 1-3) usando **Flask** y **Redis**.

## Entorno de trabajo

Hice el TP con la base de datos Redis corriendo en Docker en Linux Mint en una máquina virtual, pero trabajé en Windows para que sea más cómodo por la fluidez del SO.

![Entorno de trabajo](image.png)

## Requisitos

- Python 3
- Redis corriendo en `localhost:6379` (Docker en VM Mint)

## Instalación

```bash
pip install flask redis
```

## Ejecución

```bash
python conection_redis.py
```

Abrir `http://127.0.0.1:5000` en el navegador.

## Rutas

| Ruta | Método | Descripción |
|------|--------|-------------|
| `/` | GET | Página principal con la lista de capítulos |
| `/alquilar/<codigo>` | POST | Reserva un capítulo por 4 minutos |
| `/confirmar_pago` | POST | Confirma el pago (recibe codigo y precio del formulario) y alquila por 24hs |

## Flujo

1. El usuario ve los capítulos disponibles
2. Al hacer click en **Alquilar**, el capítulo queda **reservado** por 4 minutos (TTL en Redis)
3. Si confirma el pago con un precio, queda **alquilado** por 24 horas
4. Si no paga en 4 minutos, Redis expira la clave y vuelve a estar **disponible**

## Estructura

```
├── conection_redis.py   # Servidor Flask + Redis + HTML embebido
└── readme.md
```
## NOTAS ADICIONALES
La interfaz esta hecha directamente con claude , despues use lo que vimos en el TP1  mas consultas a la ia para ir haciendo lo demas , trate de basarme en como lo manejas los servicios de streaming con los codigos como S1E03 para los episodios 
# IMAGEN DE PAGINA
![alt text](image-1.png)