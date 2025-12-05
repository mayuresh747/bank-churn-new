import { useState, useEffect } from 'react';
import { api } from './api';
import type { Customer, PredictionResult, MessageResult } from './api';
import { Users, Activity, MessageSquare, Send, CreditCard, Globe, User, DollarSign, Briefcase, Clock, LayoutDashboard, Layers } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import clsx from 'clsx';
import { Dashboard } from './components/Dashboard';
import { BatchAnalysis } from './components/BatchAnalysis';
import { FutureScopes } from './components/FutureScopes';

function App() {
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [activeTab, setActiveTab] = useState<'dashboard' | 'customers' | 'batch' | 'futurescopes'>('dashboard');

  // Customer View State
  const [selectedCustomer, setSelectedCustomer] = useState<Customer | null>(null);
  const [prediction, setPrediction] = useState<PredictionResult | null>(null);
  const [message, setMessage] = useState<MessageResult | null>(null);
  const [editableMessage, setEditableMessage] = useState<string>('');
  const [isEditingMessage, setIsEditingMessage] = useState(false);
  const [loading, setLoading] = useState(false);
  const [msgLoading, setMsgLoading] = useState(false);
  const [emailStatus, setEmailStatus] = useState<string | null>(null);

  useEffect(() => {
    api.getCustomers().then(setCustomers).catch(console.error);
  }, []);

  const handleCustomerSelect = (customer: Customer) => {
    setSelectedCustomer(customer);
    setPrediction(null);
    setMessage(null);
    setEditableMessage('');
    setIsEditingMessage(false);
    setEmailStatus(null);
  };

  const handleCalculateRisk = async () => {
    if (!selectedCustomer) return;

    setLoading(true);
    try {
      const result = await api.predictChurn(selectedCustomer);
      setPrediction(result);
    } catch (error) {
      console.error("Prediction failed", error);
    } finally {
      setLoading(false);
    }
  };

  const handleGenerateMessage = async () => {
    if (!selectedCustomer || !prediction) return;

    setMsgLoading(true);
    try {
      const result = await api.generateMessage(
        selectedCustomer.customer_id,
        prediction.churn_probability,
        selectedCustomer
      );
      setMessage(result);
      setEditableMessage(result.message);
      setIsEditingMessage(false);
    } catch (error) {
      console.error("Message generation failed", error);
    } finally {
      setMsgLoading(false);
    }
  };

  const handleSendEmail = async () => {
    if (!selectedCustomer || !editableMessage) return;

    try {
      await api.sendEmail(
        selectedCustomer.customer_id,
        selectedCustomer.email,
        "Important: Your Banking Relationship",
        editableMessage
      );
      setEmailStatus("sent");
      setTimeout(() => setEmailStatus(null), 3000);
    } catch (error) {
      console.error("Email failed", error);
      setEmailStatus("error");
    }
  };

  return (
    <div className="min-h-screen bg-slate-900 text-white p-8 font-sans selection:bg-blue-500 selection:text-white">
      {/* Background Gradients */}
      <div className="fixed inset-0 z-0 overflow-hidden pointer-events-none">
        <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] rounded-full bg-blue-600/20 blur-[100px]" />
        <div className="absolute bottom-[-10%] right-[-10%] w-[40%] h-[40%] rounded-full bg-purple-600/20 blur-[100px]" />
      </div>

      <div className="relative z-10 max-w-7xl mx-auto space-y-8">
        {/* Header */}
        <header className="flex items-center justify-between">
          <div>
            <h1 className="text-4xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-purple-400">
              Bank Churn AI
            </h1>
            <p className="text-slate-400 mt-2">Intelligent Customer Retention System</p>
          </div>

          {/* Navigation Tabs */}
          <div className="flex bg-white/5 p-1 rounded-xl backdrop-blur-md border border-white/10">
            <NavButton
              active={activeTab === 'customers'}
              onClick={() => setActiveTab('customers')}
              icon={<Users size={18} />}
              label="Customer View"
            />
            <NavButton
              active={activeTab === 'batch'}
              onClick={() => setActiveTab('batch')}
              icon={<Layers size={18} />}
              label="Batch Analysis"
            />
            <NavButton
              active={activeTab === 'dashboard'}
              onClick={() => setActiveTab('dashboard')}
              icon={<LayoutDashboard size={18} />}
              label="Dashboard"
            />
          </div>
        </header>

        {/* Content Area */}
        <main>
          {activeTab === 'dashboard' && <Dashboard customers={customers} onNavigate={setActiveTab} />}

          {activeTab === 'batch' && <BatchAnalysis customers={customers} onCustomersUpdate={setCustomers} />}

          {activeTab === 'futurescopes' && <FutureScopes />}

          {activeTab === 'customers' && (
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
              {/* Left Sidebar: Customer List */}
              <div className="lg:col-span-3 space-y-4">
                <div className="glass-panel rounded-2xl p-4 h-[calc(100vh-12rem)] overflow-hidden flex flex-col">
                  <div className="flex items-center gap-2 mb-4 text-slate-300">
                    <Users size={20} />
                    <h2 className="font-semibold">Customers</h2>
                  </div>
                  <div className="overflow-y-auto space-y-2 pr-2 custom-scrollbar flex-1">
                    {customers.map(c => (
                      <button
                        key={c.customer_id}
                        onClick={() => handleCustomerSelect(c)}
                        className={clsx(
                          "w-full text-left p-3 rounded-xl transition-all duration-200",
                          selectedCustomer?.customer_id === c.customer_id
                            ? "bg-blue-600 text-white shadow-lg shadow-blue-900/50"
                            : "bg-white/5 hover:bg-white/10 text-slate-300"
                        )}
                      >
                        <div className="font-medium text-white">{c.customer_name}</div>
                        <div className="text-xs opacity-70 flex justify-between mt-1">
                          <span>{c.email}</span>
                        </div>
                      </button>
                    ))}
                  </div>
                </div>
              </div>

              {/* Main Content */}
              <div className="lg:col-span-9 space-y-6">
                <AnimatePresence mode="wait">
                  {selectedCustomer ? (
                    <motion.div
                      key="content"
                      initial={{ opacity: 0, y: 20 }}
                      animate={{ opacity: 1, y: 0 }}
                      exit={{ opacity: 0, y: -20 }}
                      className="space-y-6"
                    >
                      {/* Customer Profile Card */}
                      <div className="glass-panel rounded-3xl p-8 relative overflow-hidden">
                        <div className="absolute top-0 right-0 p-8 opacity-10">
                          <User size={200} />
                        </div>

                        <div className="relative z-10">
                          <div className="flex items-start justify-between mb-8">
                            <div>
                              <h2 className="text-3xl font-bold text-white mb-2">{selectedCustomer.customer_name}</h2>
                              <div className="text-slate-400 mb-4">{selectedCustomer.email}</div>
                              <div className="flex items-center gap-4 text-slate-300">
                                <span className="flex items-center gap-1"><Globe size={16} /> {selectedCustomer.country}</span>
                                <span className="flex items-center gap-1"><User size={16} /> {selectedCustomer.gender}, {selectedCustomer.age}yo</span>
                              </div>
                            </div>
                            <div className="text-right">
                              <div className="text-sm text-slate-400">Credit Score</div>
                              <div className="text-4xl font-bold text-blue-400">{selectedCustomer.credit_score}</div>
                            </div>
                          </div>

                          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                            <StatCard icon={<DollarSign />} label="Balance" value={`$${selectedCustomer.balance.toLocaleString()}`} />
                            <StatCard icon={<Briefcase />} label="Salary" value={`$${selectedCustomer.estimated_salary.toLocaleString()}`} />
                            <StatCard icon={<Clock />} label="Tenure" value={`${selectedCustomer.tenure} months`} />
                            <StatCard icon={<CreditCard />} label="Products" value={selectedCustomer.products_number} />
                          </div>
                        </div>
                      </div>

                      {/* Prediction & Action Section */}
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                        {/* Churn Prediction */}
                        <div className="glass-panel rounded-3xl p-6">
                          <h3 className="text-xl font-semibold mb-6 flex items-center gap-2">
                            <Activity className="text-purple-400" />
                            Churn Risk Analysis
                          </h3>

                          {!prediction ? (
                            <div className="flex flex-col items-center justify-center h-64 space-y-4">
                              <p className="text-slate-400 text-center">Analyze this customer's data to determine churn risk.</p>
                              <button
                                onClick={handleCalculateRisk}
                                disabled={loading}
                                className="px-6 py-3 bg-blue-600 hover:bg-blue-500 rounded-xl font-semibold shadow-lg shadow-blue-900/20 transition-all hover:scale-105 disabled:opacity-50 disabled:hover:scale-100"
                              >
                                {loading ? "Calculating..." : "Calculate Churn Risk"}
                              </button>
                            </div>
                          ) : (
                            <div className="space-y-6">
                              <div className="flex items-center justify-center py-8">
                                <div className={clsx(
                                  "w-48 h-48 rounded-full flex items-center justify-center border-8 shadow-[0_0_50px_rgba(0,0,0,0.3)]",
                                  prediction.churn_probability > 0.5
                                    ? "border-red-500 bg-red-500/10 text-red-500 shadow-red-500/20"
                                    : "border-green-500 bg-green-500/10 text-green-500 shadow-green-500/20"
                                )}>
                                  <div className="text-center">
                                    <div className="text-3xl font-bold">
                                      {prediction.churn_probability > 0.5 ? "HIGH" : "LOW"}
                                    </div>
                                    <div className="text-sm font-medium opacity-80">RISK</div>
                                  </div>
                                </div>
                              </div>
                            </div>
                          )}
                        </div>

                        {/* Action Center */}
                        <div className="glass-panel rounded-3xl p-6 flex flex-col">
                          <h3 className="text-xl font-semibold mb-6 flex items-center gap-2">
                            <MessageSquare className="text-blue-400" />
                            Retention Action
                          </h3>

                          {!message ? (
                            <div className="flex-1 flex flex-col items-center justify-center text-center space-y-4">
                              <p className="text-slate-400">Generate a personalized message based on the customer's profile and risk level.</p>
                              <button
                                onClick={handleGenerateMessage}
                                disabled={msgLoading || !prediction}
                                className="px-6 py-3 bg-gradient-to-r from-blue-600 to-purple-600 rounded-xl font-semibold hover:shadow-lg hover:scale-105 transition-all disabled:opacity-50 disabled:hover:scale-100"
                              >
                                {msgLoading ? "Generating..." : "✨ Generate Message"}
                              </button>
                            </div>
                          ) : (
                            <div className="flex-1 flex flex-col space-y-4">
                              {isEditingMessage ? (
                                <textarea
                                  value={editableMessage}
                                  onChange={(e) => setEditableMessage(e.target.value)}
                                  className="flex-1 bg-white/5 rounded-xl p-4 text-sm leading-relaxed border border-white/10 text-white resize-none focus:outline-none focus:border-blue-500"
                                  placeholder="Edit your message here..."
                                />
                              ) : (
                                <div className="flex-1 bg-white/5 rounded-xl p-4 text-sm leading-relaxed overflow-y-auto custom-scrollbar border border-white/10 whitespace-pre-wrap">
                                  {editableMessage}
                                </div>
                              )}

                              {message.personalization && (
                                <div className="text-xs text-slate-500 flex gap-2">
                                  <span className="px-2 py-1 bg-white/5 rounded">{message.personalization.tone}</span>
                                  <span className="px-2 py-1 bg-white/5 rounded">{message.personalization.segment}</span>
                                </div>
                              )}

                              <div className="flex gap-2 pt-2">
                                {!isEditingMessage ? (
                                  <>
                                    <button
                                      onClick={() => setIsEditingMessage(true)}
                                      className="px-4 py-3 bg-white/5 hover:bg-white/10 rounded-xl transition-colors font-medium"
                                    >
                                      ✏️ Edit
                                    </button>
                                    <button
                                      onClick={handleSendEmail}
                                      disabled={emailStatus === "sent"}
                                      className="flex-1 flex items-center justify-center gap-2 py-3 bg-blue-600 hover:bg-blue-500 rounded-xl font-medium transition-colors disabled:opacity-50"
                                    >
                                      {emailStatus === "sent" ? "✅ Sent!" : <><Send size={18} /> Send Email</>}
                                    </button>
                                  </>
                                ) : (
                                  <>
                                    <button
                                      onClick={() => setIsEditingMessage(false)}
                                      className="flex-1 py-3 bg-green-600 hover:bg-green-500 rounded-xl font-medium transition-colors"
                                    >
                                      💾 Save
                                    </button>
                                    <button
                                      onClick={() => {
                                        setEditableMessage(message.message);
                                        setIsEditingMessage(false);
                                      }}
                                      className="px-4 py-3 bg-white/5 hover:bg-white/10 rounded-xl transition-colors"
                                    >
                                      Cancel
                                    </button>
                                  </>
                                )}
                                <button
                                  onClick={() => {
                                    setMessage(null);
                                    setEditableMessage('');
                                    setIsEditingMessage(false);
                                  }}
                                  className="px-4 py-3 bg-white/5 hover:bg-white/10 rounded-xl transition-colors"
                                >
                                  Reset
                                </button>
                              </div>
                            </div>
                          )}
                        </div>
                      </div>
                    </motion.div>
                  ) : (
                    <div className="h-full flex items-center justify-center text-slate-500">
                      <div className="text-center">
                        <Users size={64} className="mx-auto mb-4 opacity-20" />
                        <p>Select a customer to begin analysis</p>
                      </div>
                    </div>
                  )}
                </AnimatePresence>
              </div>
            </div>
          )}
        </main>
      </div>
    </div>
  );
}

function NavButton({ active, onClick, icon, label }: { active: boolean, onClick: () => void, icon: any, label: string }) {
  return (
    <button
      onClick={onClick}
      className={clsx(
        "flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all",
        active ? "bg-blue-600 text-white shadow-lg" : "text-slate-400 hover:text-white hover:bg-white/5"
      )}
    >
      {icon}
      <span>{label}</span>
    </button>
  );
}

function StatCard({ icon, label, value }: { icon: any, label: string, value: string | number }) {
  return (
    <div className="bg-white/5 rounded-xl p-4 border border-white/5">
      <div className="flex items-center gap-2 text-slate-400 mb-1 text-sm">
        {icon}
        <span>{label}</span>
      </div>
      <div className="text-xl font-semibold text-white">{value}</div>
    </div>
  );
}

export default App;
