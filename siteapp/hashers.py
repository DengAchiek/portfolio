"""Password hashing compatible with Django and the Cloudflare Worker runtime."""

import base64
import sys

from django.contrib.auth.hashers import PBKDF2PasswordHasher
from django.utils.encoding import force_str


def worker_pbkdf2_base64(password, salt, iterations, key_length, digest):
  from js import Uint8Array, process

  crypto = process.getBuiltinModule("node:crypto")
  node_buffer = process.getBuiltinModule("node:buffer")
  if crypto is None or node_buffer is None:
    raise RuntimeError("Cloudflare's Node.js crypto modules are unavailable.")

  buffer_class = node_buffer.Buffer
  original_constructor = buffer_class.prototype.constructor
  try:
    # Pyodide can't translate Node's Buffer by its default constructor name.
    buffer_class.prototype.constructor = Uint8Array
    derived_key = crypto.pbkdf2Sync(password, salt, iterations, key_length, digest)
    derived_bytes = bytes(derived_key.to_py())
  finally:
    buffer_class.prototype.constructor = original_constructor

  return base64.b64encode(derived_bytes).decode("ascii")


class WorkerPBKDF2PasswordHasher(PBKDF2PasswordHasher):
  def encode(self, password, salt, iterations=None):
    if sys.platform != "emscripten":
      return super().encode(password, salt, iterations)

    self._check_encode_args(password, salt)
    iterations = iterations or self.iterations
    salt = force_str(salt)

    encoded_hash = worker_pbkdf2_base64(
      password,
      salt,
      iterations,
      self.digest().digest_size,
      self.digest().name,
    )
    return f"{self.algorithm}${iterations}${salt}${encoded_hash}"
