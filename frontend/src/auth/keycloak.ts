import Keycloak from 'keycloak-js';

export const keycloak = new Keycloak({
  url: import.meta.env.VITE_KEYCLOAK_URL ?? 'http://localhost:27402/auth',
  realm: 'shop',
  clientId: 'shop-frontend',
});

/** Silently restores an existing Keycloak session; never forces a login. */
export async function initKeycloak(): Promise<void> {
  try {
    await keycloak.init({
      onLoad: 'check-sso',
      pkceMethod: 'S256',
      checkLoginIframe: false,
      silentCheckSsoRedirectUri: `${window.location.origin}/silent-check-sso.html`,
    });
  } catch (err) {
    // Keycloak down or misconfigured: the shop still works anonymously.
    console.error('Keycloak init failed', err);
  }
}

/** A fresh access token, or undefined when logged out. */
export async function getToken(): Promise<string | undefined> {
  if (!keycloak.authenticated) return undefined;
  try {
    await keycloak.updateToken(30);
  } catch {
    await keycloak.login();
  }
  return keycloak.token;
}
