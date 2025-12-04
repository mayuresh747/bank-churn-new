import axios from 'axios';

const API_URL = 'http://localhost:8000/api';

export interface Customer {
    customer_id: string;
    customer_name: string;
    email: string;
    credit_score: number;
    country: string;
    gender: string;
    age: number;
    tenure: number;
    balance: number;
    products_number: number;
    credit_card: number;
    active_member: number;
    estimated_salary: number;
    churn?: number;
}

export interface PredictionResult {
    customer_id: string;
    churn_probability: number;
    risk_level: string;
    mode: string;
}

export interface MessageResult {
    customer_id: string;
    message: string;
    risk_level: string;
    mode: string;
    personalization?: {
        country: string;
        segment: string;
        tone: string;
    };
}

export interface DashboardMetrics {
    total_customers: number;
    average_churn_risk: number;
    high_risk_count: number;
    revenue_at_risk: number;
    churn_by_country: Record<string, number>;
    churn_by_age_group: Record<string, number>;
    churn_by_products: Record<string, number>;
    churn_by_credit_score: Record<string, number>;
}

export const api = {
    getCustomers: async () => {
        const response = await axios.get<Customer[]>(`${API_URL}/customers`);
        return response.data;
    },

    getDashboardMetrics: async () => {
        const response = await axios.get<DashboardMetrics>(`${API_URL}/dashboard`);
        return response.data;
    },

    batchPredict: async (customerIds: string[]) => {
        const response = await axios.post<PredictionResult[]>(`${API_URL}/batch-predict`, { customer_ids: customerIds });
        return response.data;
    },

    predictChurn: async (customer: Customer) => {
        // Map frontend model to backend expected format if needed
        const payload = {
            customer_id: customer.customer_id,
            credit_score: customer.credit_score,
            country: customer.country,
            gender: customer.gender,
            age: customer.age,
            tenure: customer.tenure,
            balance: customer.balance,
            num_products: customer.products_number,
            has_credit_card: customer.credit_card,
            is_active: customer.active_member,
            salary: customer.estimated_salary
        };
        const response = await axios.post<PredictionResult>(`${API_URL}/predict`, payload);
        return response.data;
    },

    generateMessage: async (customerId: string, churnProb: number, profile: any) => {
        const payload = {
            customer_id: customerId,
            churn_probability: churnProb,
            customer_profile: {
                customer_name: profile.customer_name,
                age: profile.age,
                country: profile.country,
                gender: profile.gender,
                tenure: profile.tenure,
                balance: profile.balance,
                num_products: profile.products_number,
                has_credit_card: profile.credit_card,
                salary: profile.estimated_salary
            }
        };
        const response = await axios.post<MessageResult>(`${API_URL}/generate-message`, payload);
        return response.data;
    },

    sendEmail: async (customerId: string, email: string, subject: string, message: string) => {
        const response = await axios.post(`${API_URL}/send-email`, {
            customer_id: customerId,
            recipient_email: email,
            subject,
            message
        });
        return response.data;
    },

    uploadCsv: async (file: File) => {
        const formData = new FormData();
        formData.append('file', file);
        const response = await axios.post<{ customers: Customer[], count: number }>(`${API_URL}/upload-csv`, formData, {
            headers: { 'Content-Type': 'multipart/form-data' }
        });
        return response.data;
    },

    batchGenerateMessages: async (customers: any[]) => {
        const response = await axios.post(`${API_URL}/batch-generate-messages`, { customers });
        return response.data;
    },

    bulkSendEmails: async (emails: { customer_id: string, email: string, subject?: string, message: string }[]) => {
        const response = await axios.post(`${API_URL}/bulk-send-emails`, { emails });
        return response.data;
    },

    generateDashboardInsights: async (metrics: {
        total_customers: number,
        average_risk: number,
        high_risk_count: number,
        revenue_at_risk: number,
        top_risk_country: string,
        churn_by_products?: Record<string, number>,
        churn_by_credit_score?: Record<string, number>
    }) => {
        const response = await axios.post(`${API_URL}/generate-dashboard-insights`, metrics);
        return response.data;
    }
};
