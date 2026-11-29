"""Optional managed identity authentication for an authorized Azure runner."""


def acquire_access_token(client_id=None):
    # Optional dependency: azure-identity. No interactive credential fallback.
    from azure.identity import ManagedIdentityCredential

    credential = ManagedIdentityCredential(client_id=client_id)
    try:
        token = credential.get_token(
            "https://analysis.windows.net/powerbi/api/.default"
        )
        if not token.token:
            raise ValueError("Empty access token")
        return token.token
    finally:
        credential.close()
