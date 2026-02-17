/** JavaScript Manual: Fetch Utilities */

export function addAuth(headers, token){
  return { ...headers, Authorization: `Bearer ${token}` };
}

