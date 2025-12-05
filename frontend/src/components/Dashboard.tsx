import { useEffect, useState } from 'react';
import { api } from '../api';
import type { DashboardMetrics, Customer } from '../api';
import { Users, AlertTriangle, DollarSign, Activity, Globe, UserPlus, CreditCard, ShoppingBag, Sparkles } from 'lucide-react';
import { motion } from 'framer-motion';

export function Dashboard({ customers, onNavigate }: { customers?: Customer[], onNavigate?: (tab: any) => void }) {
    const [metrics, setMetrics] = useState<DashboardMetrics | null>(null);
    const [loading, setLoading] = useState(true);
    const [aiInsights, setAiInsights] = useState<string | null>(null);
    const [insightsLoading, setInsightsLoading] = useState(false);

    useEffect(() => {
        const fetchMetrics = async () => {
            try {
                // If we have customers from batch analysis, calculate metrics locally
                if (customers && customers.length > 0) {
                    const analyzedCustomers = customers.filter((c: any) => c.churn_probability !== undefined);

                    if (analyzedCustomers.length > 0) {
                        const total = analyzedCustomers.length;
                        const highRisk = analyzedCustomers.filter((c: any) => c.churn_probability > 0.5);
                        const highRiskCount = highRisk.length;
                        const revenueAtRisk = highRisk.reduce((sum, c) => sum + c.balance, 0);
                        const totalRisk = analyzedCustomers.reduce((sum, c: any) => sum + c.churn_probability, 0);

                        const countryCount: Record<string, number> = {};
                        const ageGroupCount: Record<string, number> = {};
                        const productsCount: Record<string, number> = {};
                        const creditScoreCount: Record<string, number> = {};

                        highRisk.forEach(c => {
                            const country = c.country || 'Unknown';
                            countryCount[country] = (countryCount[country] || 0) + 1;

                            let ageGroup = "Unknown";
                            if (c.age < 25) ageGroup = "18-24";
                            else if (c.age < 35) ageGroup = "25-34";
                            else if (c.age < 45) ageGroup = "35-44";
                            else if (c.age < 55) ageGroup = "45-54";
                            else if (c.age < 65) ageGroup = "55-64";
                            else ageGroup = "65+";
                            ageGroupCount[ageGroup] = (ageGroupCount[ageGroup] || 0) + 1;

                            const prodKey = c.products_number > 0 ? `${c.products_number} Products` : "No Products";
                            productsCount[prodKey] = (productsCount[prodKey] || 0) + 1;

                            let csBand = "Unknown";
                            if (c.credit_score < 500) csBand = "< 500";
                            else if (c.credit_score < 600) csBand = "500-600";
                            else if (c.credit_score < 700) csBand = "600-700";
                            else csBand = "> 700";
                            creditScoreCount[csBand] = (creditScoreCount[csBand] || 0) + 1;
                        });

                        // Find top risk country
                        let topCountry = "Unknown";
                        let maxCount = 0;
                        Object.entries(countryCount).forEach(([country, count]) => {
                            if (count > maxCount) {
                                maxCount = count;
                                topCountry = country;
                            }
                        });

                        const localMetrics = {
                            total_customers: total,
                            average_churn_risk: totalRisk / total,
                            high_risk_count: highRiskCount,
                            revenue_at_risk: revenueAtRisk,
                            churn_by_country: countryCount,
                            churn_by_age_group: ageGroupCount,
                            churn_by_products: productsCount,
                            churn_by_credit_score: creditScoreCount
                        };

                        setMetrics(localMetrics);
                        setLoading(false);

                        // Generate AI Insights
                        setInsightsLoading(true);
                        try {
                            const insights = await api.generateDashboardInsights({
                                total_customers: localMetrics.total_customers,
                                average_risk: localMetrics.average_churn_risk,
                                high_risk_count: localMetrics.high_risk_count,
                                revenue_at_risk: localMetrics.revenue_at_risk,
                                top_risk_country: topCountry,
                                churn_by_products: localMetrics.churn_by_products,
                                churn_by_credit_score: localMetrics.churn_by_credit_score
                            });
                            setAiInsights(insights);
                        } catch (error) {
                            console.error("Failed to generate insights", error);
                        } finally {
                            setInsightsLoading(false);
                        }
                        return;
                    }
                }

                // Fallback to API if no local data
                const data = await api.getDashboardMetrics();
                setMetrics(data);
            } catch (error) {
                console.error(error);
            } finally {
                setLoading(false);
            }
        };

        fetchMetrics();
    }, [customers]);

    const handleRefreshInsights = async () => {
        if (!metrics) return;

        setInsightsLoading(true);
        try {
            // Find top risk country
            const countryCount = metrics.churn_by_country;
            let topCountry = "Unknown";
            let maxCount = 0;
            Object.entries(countryCount).forEach(([country, count]) => {
                if (count > maxCount) {
                    maxCount = count;
                    topCountry = country;
                }
            });

            const insights = await api.generateDashboardInsights({
                total_customers: metrics.total_customers,
                average_risk: metrics.average_churn_risk,
                high_risk_count: metrics.high_risk_count,
                revenue_at_risk: metrics.revenue_at_risk,
                top_risk_country: topCountry,
                churn_by_products: metrics.churn_by_products,
                churn_by_credit_score: metrics.churn_by_credit_score
            });
            setAiInsights(insights);
        } catch (error) {
            console.error("Failed to generate insights", error);
            setAiInsights(null);
        } finally {
            setInsightsLoading(false);
        }
    };

    if (loading) {
        return <div className="flex justify-center p-12"><div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500" /></div>;
    }

    if (!metrics) return <div>Error loading dashboard</div>;

    // Sort age groups to ensure consistent order
    const sortedAgeGroups = Object.entries(metrics.churn_by_age_group || {}).sort((a, b) => {
        const order = ["18-24", "25-34", "35-44", "45-54", "55-64", "65+", "Unknown"];
        return order.indexOf(a[0]) - order.indexOf(b[0]);
    });

    const sortedCreditScores = Object.entries(metrics.churn_by_credit_score || {}).sort((a, b) => {
        const order = ["< 500", "500-600", "600-700", "> 700", "Unknown"];
        return order.indexOf(a[0]) - order.indexOf(b[0]);
    });

    const sortedProducts = Object.entries(metrics.churn_by_products || {}).sort((a, b) => a[0].localeCompare(b[0]));

    return (
        <div className="space-y-6">
            <h2 className="text-2xl font-bold text-white mb-6">Executive Dashboard</h2>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <DashboardCard
                    title="Total Analyzed"
                    value={metrics.total_customers}
                    icon={<Users className="text-blue-400" />}
                />

                <DashboardCard
                    title="High Risk Customers"
                    value={metrics.high_risk_count}
                    icon={<AlertTriangle className="text-red-400" />}
                    alert={metrics.high_risk_count > 0}
                />
                <DashboardCard
                    title="Revenue at Risk"
                    value={`$${metrics.revenue_at_risk.toLocaleString(undefined, { maximumFractionDigits: 0 })}`}
                    icon={<DollarSign className="text-green-400" />}
                />
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <div className="glass-panel rounded-2xl p-6">
                    <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
                        <Globe size={18} className="text-blue-400" />
                        Churn Risk by Country
                    </h3>
                    <div className="space-y-4">
                        {Object.keys(metrics.churn_by_country).length === 0 ? (
                            <div className="text-slate-500 text-center py-8">No high risk customers found</div>
                        ) : (
                            Object.entries(metrics.churn_by_country).map(([country, count]) => (
                                <div key={country} className="space-y-2">
                                    <div className="flex justify-between text-sm">
                                        <span>{country}</span>
                                        <span className="text-slate-400">{count} High Risk</span>
                                    </div>
                                    <div className="h-2 bg-white/5 rounded-full overflow-hidden">
                                        <motion.div
                                            initial={{ width: 0 }}
                                            animate={{ width: `${metrics.high_risk_count > 0 ? (count / metrics.high_risk_count) * 100 : 0}%` }}
                                            className="h-full bg-gradient-to-r from-blue-500 to-purple-500"
                                        />
                                    </div>
                                </div>
                            ))
                        )}
                    </div>
                </div>

                <div className="glass-panel rounded-2xl p-6">
                    <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
                        <UserPlus size={18} className="text-orange-400" />
                        Churn Risk by Age Group
                    </h3>
                    <div className="space-y-4">
                        {sortedAgeGroups.length === 0 ? (
                            <div className="text-slate-500 text-center py-8">No high risk customers found</div>
                        ) : (
                            sortedAgeGroups.map(([ageGroup, count]) => (
                                <div key={ageGroup} className="space-y-2">
                                    <div className="flex justify-between text-sm">
                                        <span>{ageGroup}</span>
                                        <span className="text-slate-400">{count} High Risk</span>
                                    </div>
                                    <div className="h-2 bg-white/5 rounded-full overflow-hidden">
                                        <motion.div
                                            initial={{ width: 0 }}
                                            animate={{ width: `${metrics.high_risk_count > 0 ? (count / metrics.high_risk_count) * 100 : 0}%` }}
                                            className="h-full bg-gradient-to-r from-orange-500 to-red-500"
                                        />
                                    </div>
                                </div>
                            ))
                        )}
                    </div>
                </div>

                <div className="glass-panel rounded-2xl p-6">
                    <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
                        <ShoppingBag size={18} className="text-pink-400" />
                        Churn Risk by Products
                    </h3>
                    <div className="space-y-4">
                        {sortedProducts.length === 0 ? (
                            <div className="text-slate-500 text-center py-8">No high risk customers found</div>
                        ) : (
                            sortedProducts.map(([product, count]) => (
                                <div key={product} className="space-y-2">
                                    <div className="flex justify-between text-sm">
                                        <span>{product}</span>
                                        <span className="text-slate-400">{count} High Risk</span>
                                    </div>
                                    <div className="h-2 bg-white/5 rounded-full overflow-hidden">
                                        <motion.div
                                            initial={{ width: 0 }}
                                            animate={{ width: `${metrics.high_risk_count > 0 ? (count / metrics.high_risk_count) * 100 : 0}%` }}
                                            className="h-full bg-gradient-to-r from-pink-500 to-rose-500"
                                        />
                                    </div>
                                </div>
                            ))
                        )}
                    </div>
                </div>

                <div className="glass-panel rounded-2xl p-6">
                    <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
                        <CreditCard size={18} className="text-green-400" />
                        Churn Risk by Credit Score
                    </h3>
                    <div className="space-y-4">
                        {sortedCreditScores.length === 0 ? (
                            <div className="text-slate-500 text-center py-8">No high risk customers found</div>
                        ) : (
                            sortedCreditScores.map(([band, count]) => (
                                <div key={band} className="space-y-2">
                                    <div className="flex justify-between text-sm">
                                        <span>{band}</span>
                                        <span className="text-slate-400">{count} High Risk</span>
                                    </div>
                                    <div className="h-2 bg-white/5 rounded-full overflow-hidden">
                                        <motion.div
                                            initial={{ width: 0 }}
                                            animate={{ width: `${metrics.high_risk_count > 0 ? (count / metrics.high_risk_count) * 100 : 0}%` }}
                                            className="h-full bg-gradient-to-r from-green-500 to-emerald-500"
                                        />
                                    </div>
                                </div>
                            ))
                        )}
                    </div>
                </div>

                <div className="glass-panel rounded-2xl p-6 lg:col-span-2 relative">
                    <div className="flex items-center justify-between mb-4">
                        <h3 className="text-lg font-semibold flex items-center gap-2">
                            <Activity size={18} className="text-purple-400" />
                            AI Strategic Insights
                        </h3>
                        <button
                            onClick={handleRefreshInsights}
                            disabled={insightsLoading || !metrics || metrics.total_customers === 0}
                            className="flex items-center gap-2 px-3 py-1.5 bg-purple-600 hover:bg-purple-500 rounded-lg text-sm font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                        >
                            <Activity size={14} className={insightsLoading ? "animate-spin" : ""} />
                            Refresh
                        </button>
                    </div>

                    {insightsLoading ? (
                        <div className="flex flex-col items-center justify-center h-40 space-y-3">
                            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-purple-500" />
                            <span className="text-slate-400 text-sm">Analyzing portfolio metrics...</span>
                        </div>
                    ) : aiInsights ? (
                        <div
                            className="prose prose-invert prose-sm max-w-none text-slate-300"
                            dangerouslySetInnerHTML={{ __html: aiInsights }}
                        />
                    ) : (
                        <div className="text-slate-500 text-center py-8">
                            {metrics.total_customers > 0
                                ? "Unable to generate insights. Check Azure OpenAI configuration."
                                : "Run Batch Analysis to generate insights."}
                        </div>
                    )}

                    {onNavigate && (
                        <div className="absolute bottom-4 right-4">
                            <button
                                onClick={() => onNavigate('futurescopes')}
                                className="flex items-center gap-2 px-3 py-1.5 bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-500 hover:to-purple-500 rounded-lg text-xs font-bold text-white transition-all shadow-lg hover:scale-105"
                            >
                                <Sparkles size={14} />
                                Future Scopes
                            </button>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}

function DashboardCard({ title, value, icon, alert = false }: { title: string, value: string | number, icon: any, alert?: boolean }) {
    return (
        <div className={`glass-panel rounded-2xl p-6 ${alert ? 'border-red-500/30 bg-red-500/5' : ''}`}>
            <div className="flex justify-between items-start mb-4">
                <div className="p-2 bg-white/5 rounded-lg">{icon}</div>
                {alert && <span className="px-2 py-1 bg-red-500/20 text-red-400 text-xs rounded-full">Action Needed</span>}
            </div>
            <div className="text-slate-400 text-sm mb-1">{title}</div>
            <div className="text-3xl font-bold text-white">{value}</div>
        </div>
    );
}
