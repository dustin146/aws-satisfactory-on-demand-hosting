import json
import boto3
import os
from nacl.signing import VerifyKey

# --- CONFIG ---
PUBLIC_KEY = os.environ.get('DISCORD_PUBLIC_KEY')
INSTANCE_ID = os.environ.get('INSTANCE_ID')
ec2 = boto3.client('ec2', region_name='us-east-1')


def lambda_handler(event, context):
    try:
        # 1. VERIFY SIGNATURE (Fast check)
        headers = {k.lower(): v for k, v in event.get('headers', {}).items()}
        verify_key = VerifyKey(bytes.fromhex(PUBLIC_KEY))
        verify_key.verify(f"{headers['x-signature-timestamp']}{event['body']}".encode(),
                          bytes.fromhex(headers['x-signature-ed25519']))

        body_json = json.loads(event.get('body', ''))
        if body_json.get('type') == 1: return {'statusCode': 200, 'body': json.dumps({'type': 1})}

        # 2. THE SWITCHBOARD
        if body_json.get('type') == 2:
            command = body_json.get('data', {}).get('name')

            # Get current state first
            resp = ec2.describe_instances(InstanceIds=[INSTANCE_ID])
            inst = resp['Reservations'][0]['Instances'][0]
            state = inst['State']['Name'].upper()
            ip = inst.get('PublicIpAddress', 'OFFLINE')

            # --- START COMMAND ---
            if command == 'start':
                if state == 'RUNNING':
                    msg = f"✅ Server is already alive at `{ip}:7777`"
                else:
                    ec2.start_instances(InstanceIds=[INSTANCE_ID])
                    msg = "🚀 **Start command sent!** Give it about 2 minutes to boot up, then run `/status` to get the new IP."

            # --- STOP COMMAND ---
            elif command == 'stop':
                if state == 'STOPPED':
                    msg = "😴 Server is already powered down."
                else:
                    ec2.stop_instances(InstanceIds=[INSTANCE_ID])
                    msg = "🛑 **Shutting down...** Saving your factory and stopping the bill."

            # --- STATUS/CONNECT COMMAND ---
            else:
                msg = f"🖥️ **Status:** {state}\n🌐 **IP:** `{ip}:7777`"

            return {
                'statusCode': 200,
                'headers': {'Content-Type': 'application/json'},
                'body': json.dumps({
                    'type': 4,
                    'data': {'content': msg}
                })
            }

    except Exception as e:
        print(f"CRASH: {str(e)}")
        return {'statusCode': 401, 'body': 'Invalid request'}