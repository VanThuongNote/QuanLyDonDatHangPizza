/**
 * AuthContext - Quản lý trạng thái xác thực (tương đương AuthContext/Provider trong React)
 * Lưu/đọc JWT token từ localStorage, tự động refresh khi hết hạn
 */
const AuthContext = {
    // Keys lưu trong localStorage
    TOKEN_KEY: 'token',
    REFRESH_KEY: 'refresh_token',
    USER_KEY: 'user_data',

    /**
     * Lưu token vào localStorage sau đăng nhập
     */
    setTokens(accessToken, refreshToken) {
        localStorage.setItem(this.TOKEN_KEY, accessToken);
        localStorage.setItem(this.REFRESH_KEY, refreshToken);
    },

    /**
     * Lưu thông tin user vào localStorage
     */
    setUser(userData) {
        localStorage.setItem(this.USER_KEY, JSON.stringify(userData));
    },

    /**
     * Lấy access token
     */
    getAccessToken() {
        return localStorage.getItem(this.TOKEN_KEY);
    },

    /**
     * Lấy refresh token
     */
    getRefreshToken() {
        return localStorage.getItem(this.REFRESH_KEY);
    },

    /**
     * Lấy thông tin user đã lưu
     */
    getUser() {
        const data = localStorage.getItem(this.USER_KEY);
        return data ? JSON.parse(data) : null;
    },

    /**
     * Kiểm tra đã đăng nhập chưa
     */
    isAuthenticated() {
        return !!this.getAccessToken();
    },

    /**
     * Đăng xuất - xóa tất cả token và user data
     */
    logout() {
        localStorage.removeItem(this.TOKEN_KEY);
        localStorage.removeItem(this.REFRESH_KEY);
        localStorage.removeItem(this.USER_KEY);
    },

    /**
     * Đăng nhập qua API - lưu token vào localStorage
     * @param {string} email
     * @param {string} password
     * @returns {Promise<object>} response data
     */
    async login(email, password) {
        const response = await fetch('/api/login/', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password }),
        });

        const data = await response.json();

        if (response.ok && data.tokens) {
            this.setTokens(data.tokens.access, data.tokens.refresh);
            this.setUser(data.user);
        }

        return { ok: response.ok, data };
    },

    /**
     * Đăng ký qua API
     */
    async register(email, password, name, phone) {
        const response = await fetch('/api/register/', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password, name, phone }),
        });

        const data = await response.json();

        if (response.ok && data.tokens) {
            this.setTokens(data.tokens.access, data.tokens.refresh);
            this.setUser(data.user);
        }

        return { ok: response.ok, data };
    },

    /**
     * Refresh access token khi hết hạn
     * @returns {Promise<boolean>} true nếu refresh thành công
     */
    async refreshAccessToken() {
        const refreshToken = this.getRefreshToken();
        if (!refreshToken) return false;

        try {
            const response = await fetch('/api/token/refresh/', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ refresh: refreshToken }),
            });

            if (response.ok) {
                const data = await response.json();
                localStorage.setItem(this.TOKEN_KEY, data.access);
                if (data.refresh) {
                    localStorage.setItem(this.REFRESH_KEY, data.refresh);
                }
                return true;
            } else {
                // Refresh token cũng hết hạn → logout
                this.logout();
                return false;
            }
        } catch (error) {
            console.error('Token refresh failed:', error);
            this.logout();
            return false;
        }
    },

    /**
     * Fetch có xác thực JWT - tự động refresh nếu 401
     * @param {string} url
     * @param {object} options
     * @returns {Promise<Response>}
     */
    async authFetch(url, options = {}) {
        const token = this.getAccessToken();
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers,
        };

        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }

        let response = await fetch(url, { ...options, headers });

        // Nếu 401 → thử refresh token rồi gọi lại
        if (response.status === 401) {
            const refreshed = await this.refreshAccessToken();
            if (refreshed) {
                headers['Authorization'] = `Bearer ${this.getAccessToken()}`;
                response = await fetch(url, { ...options, headers });
            }
        }

        return response;
    },

    /**
     * Lấy hồ sơ người dùng từ API
     * @returns {Promise<object|null>}
     */
    async getProfile() {
        try {
            const response = await this.authFetch('/api/profile/');
            if (response.ok) {
                const data = await response.json();
                this.setUser(data.user);
                return data.user;
            }
            return null;
        } catch (error) {
            console.error('Get profile failed:', error);
            return null;
        }
    }
};

/**
 * ProtectedRoute - Bảo vệ trang yêu cầu đăng nhập
 * Gọi hàm này ở đầu các trang cần bảo vệ phía client
 * @param {string} redirectUrl - URL chuyển hướng khi chưa đăng nhập (mặc định: /login/)
 */
function protectedRoute(redirectUrl = '/login/') {
    if (!AuthContext.isAuthenticated()) {
        window.location.href = redirectUrl;
        return false;
    }
    return true;
}

// Export cho sử dụng toàn cục
window.AuthContext = AuthContext;
window.protectedRoute = protectedRoute;
