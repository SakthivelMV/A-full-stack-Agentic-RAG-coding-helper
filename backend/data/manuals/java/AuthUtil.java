/* Java Manual: Client Utilities */

public class AuthUtil {
    public static java.util.Map<String,String> addAuth(java.util.Map<String,String> headers, String token){
        java.util.Map<String,String> h = new java.util.HashMap<>(headers);
        h.put("Authorization", "Bearer " + token);
        return h;
    }
}
