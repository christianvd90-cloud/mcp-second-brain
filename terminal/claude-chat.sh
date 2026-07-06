#!/bin/bash

# claude-chat v2 - Multi-line safe
# El mensaje se envía SOLO cuando escribes ;; en una línea sola (o al final)
# Esto evita que pegar texto multi-línea dispare múltiples mensajes.

API_KEY="${ANTHROPIC_API_KEY}"
MODEL="${1:-claude-opus-4-6}"
HISTORY_FILE="$HOME/.claude_chat_history.json"
BUFFER_FILE="/tmp/claude_chat_buffer_$$.txt"

trap "rm -f $BUFFER_FILE" EXIT

if [[ -z "$API_KEY" ]]; then
    echo "Error: ANTHROPIC_API_KEY no configurada"
    exit 1
fi

if [[ ! -f "$HISTORY_FILE" ]]; then
    echo '{"messages": []}' > "$HISTORY_FILE"
fi

send_message() {
    local msg_file="$1"

    export CLAUDE_MSG_FILE="$msg_file"
    export CLAUDE_HISTORY_FILE="$HISTORY_FILE"
    export CLAUDE_MODEL="$MODEL"

    python3 << 'PYTHON'
import json
import os
import re
import subprocess

api_key = os.environ['ANTHROPIC_API_KEY']
history_file = os.environ['CLAUDE_HISTORY_FILE']
msg_file = os.environ['CLAUDE_MSG_FILE']
model = os.environ['CLAUDE_MODEL']

with open(msg_file, 'r') as f:
    user_msg = f.read().strip()

# Procesar menciones @archivo (incluye contenido del archivo)
def include_file(match):
    path = os.path.expanduser(match.group(1))
    if os.path.isfile(path):
        try:
            with open(path, 'r') as fh:
                content = fh.read()
            print(f"[incluido: {path}]")
            return f"\n[Archivo: {path}]\n```\n{content}\n```\n"
        except Exception:
            return match.group(0)
    return match.group(0)

user_msg = re.sub(r'@([A-Za-z0-9_./~\-]+)', include_file, user_msg)

with open(history_file) as f:
    hist = json.load(f)

hist['messages'].append({'role': 'user', 'content': user_msg})

req = {
    'model': model,
    'max_tokens': 2000,
    'messages': hist['messages']
}

resp = subprocess.run(
    ['curl', '-s', '-X', 'POST', 'https://api.anthropic.com/v1/messages',
     '-H', f'x-api-key: {api_key}',
     '-H', 'anthropic-version: 2023-06-01',
     '-H', 'content-type: application/json',
     '-d', json.dumps(req)],
    capture_output=True, text=True
)

try:
    data = json.loads(resp.stdout)
    if 'content' in data and data['content']:
        msg = data['content'][0]['text']
        print(msg)
        hist['messages'].append({'role': 'assistant', 'content': msg})
        with open(history_file, 'w') as f:
            json.dump(hist, f)
    else:
        err = data.get('error', {}).get('message', 'Unknown error')
        print(f"ERROR: {err}")
        # No guardamos el mensaje de usuario si falló, para no gastar tokens repitiendo
        hist['messages'].pop()
        with open(history_file, 'w') as f:
            json.dump(hist, f)
except Exception as e:
    print(f"ERROR: {e}")
PYTHON
}

echo -e "\033[0;34m╔══════════════════════════════════════════════╗\033[0m"
echo -e "\033[0;34m║  Claude Chat v2 (multi-line safe)            ║\033[0m"
echo -e "\033[0;34m║  Modelo: $MODEL\033[0m"
echo -e "\033[0;34m╚══════════════════════════════════════════════╝\033[0m"
echo -e "\033[1;33mCómo funciona:\033[0m"
echo -e "  1. Escribe o PEGA tu mensaje (puede tener muchas líneas)"
echo -e "  2. NADA se envía todavía"
echo -e "  3. Escribe \033[0;32m;;\033[0m en una línea sola y presiona Enter → se envía"
echo -e "  Comandos: \033[0;32mexit\033[0m  \033[0;32mclear\033[0m (historial)  \033[0;32mcancel\033[0m (descarta mensaje actual)"
echo ""

> "$BUFFER_FILE"
buffering=false

while true; do
    if [[ "$buffering" == false ]]; then
        echo -n -e "\033[0;32mYou> \033[0m"
    fi

    IFS= read -r line || { echo; exit 0; }

    # Comandos solo válidos si el buffer está vacío
    if [[ "$buffering" == false ]]; then
        case "$line" in
            exit|quit)
                echo -e "\033[1;33m✓ Chat guardado\033[0m"
                exit 0
                ;;
            clear)
                echo '{"messages": []}' > "$HISTORY_FILE"
                echo -e "\033[1;33m✓ Historial limpiado\033[0m"
                continue
                ;;
            "")
                continue
                ;;
        esac
    fi

    # Cancelar mensaje en construcción
    if [[ "$line" == "cancel" ]]; then
        > "$BUFFER_FILE"
        buffering=false
        echo -e "\033[1;33m✗ Mensaje descartado\033[0m"
        continue
    fi

    # Detectar delimitador de envío ;;
    if [[ "$line" == ";;" ]]; then
        if [[ -s "$BUFFER_FILE" ]]; then
            echo ""
            echo -e "\033[0;32mClaude:\033[0m"
            send_message "$BUFFER_FILE"
            echo ""
        else
            echo -e "\033[1;33m(nada que enviar)\033[0m"
        fi
        > "$BUFFER_FILE"
        buffering=false
        continue
    fi

    # Si la línea TERMINA en ;; → agregar y enviar
    if [[ "$line" == *";;" ]]; then
        echo "${line%;;}" >> "$BUFFER_FILE"
        echo ""
        echo -e "\033[0;32mClaude:\033[0m"
        send_message "$BUFFER_FILE"
        echo ""
        > "$BUFFER_FILE"
        buffering=false
        continue
    fi

    # Acumular línea en buffer (NO se envía nada)
    echo "$line" >> "$BUFFER_FILE"
    buffering=true
done
