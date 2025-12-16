from django.core.management.base import BaseCommand
from django.conf import settings
import os
import base64

try:
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.hazmat.primitives import serialization
except Exception:
    ec = None


def _b64url(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode('ascii')


class Command(BaseCommand):
    help = 'Generate VAPID keypair (public + private) for WebPush. Optionally write to .env'

    def add_arguments(self, parser):
        parser.add_argument('--write-env', action='store_true', help='Append keys to .env in project root')
        parser.add_argument('--env-path', type=str, default=None, help='Path to .env file (overrides default)')

    def handle(self, *args, **options):
        if ec is None:
            self.stderr.write('cryptography package is required. Install with: pip install cryptography')
            return

        # generate private key (SECP256R1 / prime256v1)
        private_key = ec.generate_private_key(ec.SECP256R1())

        # private key as 32-byte big endian
        priv_num = private_key.private_numbers().private_value
        priv_bytes = priv_num.to_bytes(32, 'big')

        # public key in uncompressed form: 0x04 || X || Y
        public_numbers = private_key.public_key().public_numbers()
        x = public_numbers.x.to_bytes(32, 'big')
        y = public_numbers.y.to_bytes(32, 'big')
        pub_bytes = b'\x04' + x + y

        vapid_private = _b64url(priv_bytes)
        vapid_public = _b64url(pub_bytes)

        self.stdout.write('VAPID Public Key:')
        self.stdout.write(vapid_public)
        self.stdout.write('')
        self.stdout.write('VAPID Private Key:')
        self.stdout.write(vapid_private)
        self.stdout.write('')

        if options.get('write_env'):
            env_path = options.get('env_path') or os.path.join(settings.BASE_DIR, '.env')
            try:
                with open(env_path, 'a') as f:
                    f.write('\n# VAPID keys for WebPush\n')
                    f.write(f'WEBPUSH_VAPID_PUBLIC={vapid_public}\n')
                    f.write(f'WEBPUSH_VAPID_PRIVATE={vapid_private}\n')
                self.stdout.write(f'Keys appended to {env_path}')
            except Exception as e:
                self.stderr.write(f'Failed to write to {env_path}: {e}')
