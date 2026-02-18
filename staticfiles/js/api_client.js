// API Client for VRL Logistics Frontend
class APIClient {
    constructor() {
        this.baseURL = '/api';
        this.token = localStorage.getItem('access_token');
        this.refreshToken = localStorage.getItem('refresh_token');
    }
    
    // Set Authorization Header
    getHeaders(includeAuth = true) {
        const headers = {
            'Content-Type': 'application/json',
        };
        
        if (includeAuth && this.token) {
            headers['Authorization'] = `Bearer ${this.token}`;
        }
        
        return headers;
    }
    
    // Login
    async login(email, password) {
        try {
            const response = await fetch(`${this.baseURL}/auth/login/`, {
                method: 'POST',
                headers: this.getHeaders(false),
                body: JSON.stringify({ email, password })
            });
            
            if (response.ok) {
                const data = await response.json();
                this.setTokens(data.access, data.refresh);
                return data;
            } else {
                const error = await response.json();
                throw new Error(error.detail || 'Login failed');
            }
        } catch (error) {
            console.error('Login error:', error);
            throw error;
        }
    }
    
    // Register
    async register(email, password, password_confirm, first_name, last_name, role) {
        try {
            const response = await fetch(`${this.baseURL}/auth/register/`, {
                method: 'POST',
                headers: this.getHeaders(false),
                body: JSON.stringify({
                    email,
                    password,
                    password_confirm,
                    first_name,
                    last_name,
                    role
                })
            });
            
            if (response.ok) {
                return await response.json();
            } else {
                const error = await response.json();
                throw new Error(error.email?.[0] || error.password?.[0] || 'Registration failed');
            }
        } catch (error) {
            console.error('Registration error:', error);
            throw error;
        }
    }
    
    // Set tokens
    setTokens(accessToken, refreshToken) {
        this.token = accessToken;
        this.refreshToken = refreshToken;
        localStorage.setItem('access_token', accessToken);
        localStorage.setItem('refresh_token', refreshToken);
    }
    
    // Logout
    logout() {
        this.token = null;
        this.refreshToken = null;
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
    }
    
    // Generic GET
    async get(endpoint) {
        try {
            const response = await fetch(`${this.baseURL}${endpoint}`, {
                method: 'GET',
                headers: this.getHeaders()
            });
            
            if (response.status === 401) {
                await this.refreshAccessToken();
                return this.get(endpoint);
            }
            
            if (response.ok) {
                return await response.json();
            } else {
                const error = await response.json();
                throw new Error(JSON.stringify(error));
            }
        } catch (error) {
            console.error('GET error:', error);
            throw error;
        }
    }
    
    // Generic POST
    async post(endpoint, data) {
        try {
            const response = await fetch(`${this.baseURL}${endpoint}`, {
                method: 'POST',
                headers: this.getHeaders(),
                body: JSON.stringify(data)
            });
            
            if (response.status === 401) {
                await this.refreshAccessToken();
                return this.post(endpoint, data);
            }
            
            if (response.ok) {
                return await response.json();
            } else {
                const error = await response.json();
                throw new Error(JSON.stringify(error));
            }
        } catch (error) {
            console.error('POST error:', error);
            throw error;
        }
    }
    
    // Generic PATCH
    async patch(endpoint, data) {
        try {
            const response = await fetch(`${this.baseURL}${endpoint}`, {
                method: 'PATCH',
                headers: this.getHeaders(),
                body: JSON.stringify(data)
            });
            
            if (response.status === 401) {
                await this.refreshAccessToken();
                return this.patch(endpoint, data);
            }
            
            if (response.ok) {
                return await response.json();
            } else {
                const error = await response.json();
                throw new Error(JSON.stringify(error));
            }
        } catch (error) {
            console.error('PATCH error:', error);
            throw error;
        }
    }
    
    // Refresh Access Token
    async refreshAccessToken() {
        try {
            const response = await fetch(`${this.baseURL}/auth/token/refresh/`, {
                method: 'POST',
                headers: this.getHeaders(false),
                body: JSON.stringify({ refresh: this.refreshToken })
            });
            
            if (response.ok) {
                const data = await response.json();
                this.token = data.access;
                localStorage.setItem('access_token', data.access);
                return true;
            } else {
                this.logout();
                window.location.href = '/login/';
                return false;
            }
        } catch (error) {
            console.error('Token refresh error:', error);
            this.logout();
            window.location.href = '/login/';
            return false;
        }
    }
    
    // Customer API Methods
    async createPickup(data) {
        return this.post('/logistics/pickups/', data);
    }
    
    async getMyPickups() {
        return this.get('/logistics/pickups/');
    }
    
    async getPickupDetail(pickupId) {
        return this.get(`/logistics/pickups/${pickupId}/`);
    }
    
    // Admin API Methods
    async getAllPickups(status = null) {
        let endpoint = '/logistics/pickups/';
        if (status) {
            endpoint += `?status=${status}`;
        }
        return this.get(endpoint);
    }
    
    async approvePickup(pickupId) {
        return this.patch(`/logistics/pickups/${pickupId}/approve/`, {});
    }
    
    async rejectPickup(pickupId, admin_notes = '') {
        return this.patch(`/logistics/pickups/${pickupId}/reject/`, { admin_notes });
    }
    
    async assignDriver(pickupId, driverId) {
        return this.patch(`/logistics/pickups/${pickupId}/assign_driver/`, { driver_id: driverId });
    }
    
    async getDrivers() {
        return this.get('/logistics/drivers/');
    }
    
    // Tracking API Methods
    async updateDriverLocation(latitude, longitude, speed = null, accuracy = null) {
        return this.post('/tracking/update_location/', {
            latitude,
            longitude,
            speed,
            accuracy
        });
    }
    
    async getActiveDrivers() {
        return this.get('/tracking/active_drivers/');
    }
    
    async getPickupTracking(pickupId) {
        return this.get(`/tracking/pickup_tracking/?pickup_id=${pickupId}`);
    }
    
    // Notification API Methods
    async getNotifications() {
        return this.get('/notifications/');
    }
    
    async markNotificationAsRead(notificationId) {
        return this.patch(`/notifications/${notificationId}/mark_as_read/`, {});
    }
    
    // Chatbot API Methods
    async sendChatMessage(message) {
        return this.post('/chatbot/chat/', { message });
    }
    
    async getChatHistory() {
        return this.get('/chatbot/history/');
    }
    
    // Upload API Methods
    async uploadFile(pickupId, fileType, formData) {
        const headers = this.getHeaders();
        delete headers['Content-Type']; // Let browser set multipart boundary
        
        formData.append('pickup_request', pickupId);
        formData.append('file_type', fileType);
        
        try {
            const response = await fetch(`${this.baseURL}/logistics/uploads/`, {
                method: 'POST',
                headers: { 'Authorization': `Bearer ${this.token}` },
                body: formData
            });
            
            if (response.ok) {
                return await response.json();
            } else {
                const error = await response.json();
                throw new Error(JSON.stringify(error));
            }
        } catch (error) {
            console.error('Upload error:', error);
            throw error;
        }
    }
}

// Global API client instance
const api = new APIClient();
