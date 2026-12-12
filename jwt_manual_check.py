from app.core.security import (
    create_access_token,
    decode_access_token
)


# 1. Generate a valid token
token = create_access_token(
    user_id=1,
    role="admin",
    token_version=0
)

# 2. Decode the valid token
decoded = decode_access_token(token)

print("Valid Token:", decoded is not None)
print("Decoded Payload:", decoded)


# 3. Test an invalid token
invalid_token = "invalid.token.value"

decoded_invalid = decode_access_token(invalid_token)

print("\nInvalid Token:", decoded_invalid is None)
print("Invalid Payload:", decoded_invalid)