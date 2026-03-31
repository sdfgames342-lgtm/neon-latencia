# meta developer: @Neon_Ivy
# scope: ultroid
# description: Monitor de telemetría con animación fluida y parada de emergencia.

"""
# 🌿 Neon Monitor (Open Source)
# --------------------------------------------------
# Monitor de red dinámico para Ultroid Userbot.
# 
# 🛠️ STATUS: Beta / Faltan pruebas de carga intensivas.
# ⚖️ LICENSE: Open Source.
# 👤 DEV: @Neon_Ivy (Se agradece mención si se utiliza o distribuye).
# --------------------------------------------------
# COMANDOS:
# .limite - Inicia el monitoreo de RTT, Jitter y capacidad de mensajes.
# .lstop  - Detiene el proceso de forma segura (Emergencia).
# --------------------------------------------------
"""

import time
import asyncio
import statistics
from pyUltroid import *
from pyUltroid._misc._decorators import ultroid_cmd
from pyUltroid._misc._wrappers import eor

# Variable global para controlar el estado del monitor
MONITOR_ACTIVO = {}

@ultroid_cmd(pattern="limite$")
async def monitor_animado(e):
    global MONITOR_ACTIVO
    chat_id = e.chat_id
    
    # Si ya hay uno corriendo en este chat, avisamos
    if MONITOR_ACTIVO.get(chat_id):
        return await eor(e, "⚠️ `Ya hay un monitor activo en este chat. Usa .lstop primero.`")

    MONITOR_ACTIVO[chat_id] = True
    msg = await eor(e, "📊 `Iniciando telemetría...` [Dev: @Neon_Ivy]")
    
    # Frames de la animación del barquito
    frames = [
        "⊹ ࣪ 𓊝﹏﹏𓂁﹏⊹ ࣪ ˖", 
        "⊹ ࣪ ﹏𓊝﹏𓂁﹏⊹ ࣪ ˖", 
        "⊹ ࣪ ﹏﹏𓊝𓂁﹏⊹ ࣪ ˖", 
        "⊹ ࣪ ﹏𓂁𓊝﹏﹏⊹ ࣪ ˖",
        "⊹ ࣪ ﹏𓂁﹏𓊝﹏⊹ ࣪ ˖", 
        "⊹ ࣪ 𓂁﹏﹏﹏𓊝⊹ ࣪ ˖"
    ]
    
    rtt_history = []
    me = await e.client.get_me()
    name = me.first_name or "Usuario"
    is_p = 1 if getattr(me, 'premium', False) else 0
    idx = 0

    try:
        while MONITOR_ACTIVO.get(chat_id):
            # 1. Medición rápida
            start = time.time()
            await e.client.get_me()
            end = time.time()
            
            rtt = (end - start) * 1000
            rtt_history.append(rtt)
            if len(rtt_history) > 20: rtt_history.pop(0)
            
            jitter = statistics.stdev(rtt_history) if len(rtt_history) > 1 else 0
            l_max = (1.0 * (1 + is_p)) / ((rtt + 50) / 1000.0)

            # 2. Construcción del tablero
            barquito = frames[idx % len(frames)]
            res = (
                f"-ˏ✄┈┈┈┈┈┈┈┈┈📊 **{name}**┈┈┈┈┈┈┈┈┈┈\n"
                f"⁞ **RTT:** {round(rtt)}ms | **Jitter:** {round(jitter)}ms\n"
                f"⁞ **Capacidad:** {round(l_max, 2)} msg/seg\n"
                f"{barquito}\n"
                f"  `Monitor by @Neon_Ivy | (.lstop)`"
            )

            await msg.edit(res, parse_mode="md")
            
            idx += 1
            await asyncio.sleep(5) # Intervalo de seguridad

    except Exception as err:
        print(f"Error en monitor: {err}")
    finally:
        MONITOR_ACTIVO[chat_id] = False
        await msg.edit(f"✅ **Monitor Finalizado**\n{frames[0]}\n`Handshake cerrado por @Neon_Ivy`")

@ultroid_cmd(pattern="lstop$")
async def detener_monitor(e):
    global MONITOR_ACTIVO
    chat_id = e.chat_id
    
    if MONITOR_ACTIVO.get(chat_id):
        MONITOR_ACTIVO[chat_id] = False
        await eor(e, "🛑 `Deteniendo procesos...`", time=3)
    else:
        await eor(e, "❓ `No hay procesos activos.`", time=3)

