import { useState, useRef, useEffect } from 'react';
import { api } from '../api';
import type { Customer } from '../api';
import { Upload, Play, Download, CheckCircle, Mail, Loader, Edit2, Check, X } from 'lucide-react';

interface CustomerWithPrediction extends Customer {
    churn_probability?: number;
    risk_level?: string;
    selected?: boolean;
    message?: string;
    message_generated?: boolean;
}

export function BatchAnalysis({ customers: propsCustomers, onCustomersUpdate }: { customers: Customer[], onCustomersUpdate: (customers: Customer[]) => void }) {
    const [customers, setCustomers] = useState<CustomerWithPrediction[]>([]);
    const [uploadedFile, setUploadedFile] = useState<File | null>(null);
    const [processing, setProcessing] = useState(false);
    const [generatingMessages, setGeneratingMessages] = useState(false);
    const [sendingEmails, setSendingEmails] = useState(false);
    const [editingCustomerId, setEditingCustomerId] = useState<string | null>(null);
    const [editedMessage, setEditedMessage] = useState('');
    const fileInputRef = useRef<HTMLInputElement>(null);

    // Initialize local state from parent state
    useEffect(() => {
        if (propsCustomers && propsCustomers.length > 0) {
            // Merge parent data with existing local state to preserve selections and messages
            const merged = propsCustomers.map((parentCust: any) => {
                const existing = customers.find(c => c.customer_id === parentCust.customer_id);
                if (existing) {
                    // Customer exists locally - merge parent data (predictions) with local state (selections, messages)
                    return {
                        ...parentCust,
                        selected: existing.selected,
                        message: existing.message,
                        message_generated: existing.message_generated,
                        risk_level: parentCust.risk_level || existing.risk_level,
                        churn_probability: parentCust.churn_probability ?? existing.churn_probability
                    };
                }
                // New customer from parent
                return { ...parentCust, selected: false };
            });
            setCustomers(merged as CustomerWithPrediction[]);
        }
    }, [propsCustomers]); // Deliberately omit 'customers' from deps to avoid infinite loop

    const handleFileSelect = async (e: React.ChangeEvent<HTMLInputElement>) => {
        const file = e.target.files?.[0];
        if (!file) return;

        setUploadedFile(file);
        try {
            const data = await api.uploadCsv(file);
            const newCustomers = data.customers.map(c => ({ ...c, selected: false }));
            setCustomers(newCustomers);
            onCustomersUpdate(newCustomers); // Sync with parent immediately
        } catch (error) {
            console.error("CSV upload failed", error);
            alert("Failed to upload CSV. Please check the file format.");
        }
    };

    const handleRunAnalysis = async () => {
        // Filter for selected customers, or warn if none selected
        const selectedIndices = customers.map((c, i) => c.selected ? i : -1).filter(i => i !== -1);

        if (selectedIndices.length === 0) {
            alert("Please select customers to analyze first.");
            return;
        }

        setProcessing(true);
        try {
            const updatedCustomers = [...customers];

            // Run predictions ONLY for selected customers
            for (const i of selectedIndices) {
                const c = updatedCustomers[i];
                try {
                    const result = await api.predictChurn(c);
                    updatedCustomers[i] = {
                        ...c,
                        churn_probability: result.churn_probability,
                        risk_level: result.churn_probability > 0.5 ? 'High' : 'Low'
                    };
                    setCustomers([...updatedCustomers]); // Update local UI
                    onCustomersUpdate([...updatedCustomers]); // Sync with parent
                } catch (error) {
                    console.error(`Prediction failed for customer ${c.customer_id}`, error);
                }
            }
        } catch (error) {
            console.error("Batch analysis failed", error);
        } finally {
            setProcessing(false);
        }
    };

    const handleSelectAll = (checked: boolean) => {
        setCustomers(customers.map(c => ({
            ...c,
            selected: checked
        })));
    };

    const handleSelectCustomer = (customerId: string, checked: boolean) => {
        setCustomers(customers.map(c =>
            c.customer_id === customerId ? { ...c, selected: checked } : c
        ));
    };

    const handleGenerateMessages = async () => {
        const selectedCustomers = customers.filter(c => c.selected && c.churn_probability !== undefined);

        if (selectedCustomers.length === 0) {
            alert("Please select at least one customer with risk analysis completed");
            return;
        }

        setGeneratingMessages(true);
        try {
            const results = await api.batchGenerateMessages(selectedCustomers);

            // Update customers with generated messages
            const updatedCustomers = customers.map(c => {
                const result = results.find((r: any) => r.customer_id === c.customer_id);
                if (result && !result.error) {
                    return {
                        ...c,
                        message: result.message,
                        message_generated: true
                    };
                }
                return c;
            });

            setCustomers(updatedCustomers);
        } catch (error) {
            console.error("Message generation failed", error);
            alert("Failed to generate messages. Please try again.");
        } finally {
            setGeneratingMessages(false);
        }
    };

    const handleSendEmails = async () => {
        const customersToEmail = customers.filter(c => c.selected && c.message);

        if (customersToEmail.length === 0) {
            alert("Please select customers with generated messages");
            return;
        }

        if (!confirm(`Send emails to ${customersToEmail.length} customer(s)?`)) {
            return;
        }

        setSendingEmails(true);
        try {
            const emails = customersToEmail.map(c => ({
                customer_id: c.customer_id,
                email: c.email,
                subject: "Important: Your Banking Relationship",
                message: c.message!
            }));

            await api.bulkSendEmails(emails);
            alert(`Successfully sent ${emails.length} email(s)!`);
        } catch (error) {
            console.error("Email sending failed", error);
            alert("Failed to send some emails. Check console for details.");
        } finally {
            setSendingEmails(false);
        }
    };

    const handleEditMessage = (customerId: string, currentMessage: string) => {
        setEditingCustomerId(customerId);
        setEditedMessage(currentMessage);
    };

    const handleSaveMessage = (customerId: string) => {
        setCustomers(customers.map(c =>
            c.customer_id === customerId ? { ...c, message: editedMessage } : c
        ));
        setEditingCustomerId(null);
        setEditedMessage('');
    };

    const downloadCSV = () => {
        const headers = ["Customer ID", "Name", "Email", "Risk Level", "Churn Probability"];
        const rows = customers
            .filter(c => c.churn_probability !== undefined)
            .map(c => [
                c.customer_id,
                c.customer_name,
                c.email,
                c.risk_level || 'Unknown',
                c.churn_probability?.toFixed(4) || 'N/A'
            ]);
        const csvContent = [headers, ...rows].map(e => e.join(",")).join("\n");
        const blob = new Blob([csvContent], { type: 'text/csv' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'batch_analysis_results.csv';
        a.click();
    };

    const handleFutureFeature = (feature: string) => {
        alert(`Future scope: ${feature} feature can be added by implementing the API endpoints.`);
    };

    const selectedCount = customers.filter(c => c.selected).length;
    const analyzedCount = customers.filter(c => c.churn_probability !== undefined).length;

    return (
        <div className="space-y-6">
            {/* Header with Actions */}
            <div className="flex flex-wrap justify-between items-center gap-4">
                <h2 className="text-2xl font-bold text-white">Batch Analysis</h2>
                <div className="flex flex-wrap gap-3">
                    <input
                        ref={fileInputRef}
                        type="file"
                        accept=".csv"
                        onChange={handleFileSelect}
                        className="hidden"
                    />
                    <button
                        onClick={() => fileInputRef.current?.click()}
                        className="flex items-center gap-2 px-4 py-2 bg-purple-600 hover:bg-purple-500 rounded-lg font-medium transition-colors"
                        title="Upload a CSV file with customer data"
                    >
                        <Upload size={18} /> Upload CSV
                    </button>

                    <button
                        onClick={handleRunAnalysis}
                        disabled={processing || customers.length === 0}
                        className="flex items-center gap-2 px-4 py-2 bg-blue-600 hover:bg-blue-500 rounded-lg font-medium disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                        title={customers.length === 0 ? "Upload customers first" : "Run risk analysis on selected customers"}
                    >
                        {processing ? <Loader size={18} className="animate-spin" /> : <Play size={18} />}
                        Run Analysis ({customers.length})
                    </button>

                    <button
                        onClick={handleGenerateMessages}
                        disabled={generatingMessages || selectedCount === 0 || analyzedCount === 0}
                        className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-blue-600 to-purple-600 hover:opacity-90 rounded-lg font-medium disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                        title={analyzedCount === 0 ? "Run analysis first" : selectedCount === 0 ? "Select customers first" : "Generate retention messages"}
                    >
                        {generatingMessages ? <Loader size={18} className="animate-spin" /> : <Mail size={18} />}
                        Generate Messages ({selectedCount})
                    </button>

                    <button
                        onClick={handleSendEmails}
                        disabled={sendingEmails || !customers.some(c => c.selected && c.message)}
                        className="flex items-center gap-2 px-4 py-2 bg-green-600 hover:bg-green-500 rounded-lg font-medium disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                        title={!customers.some(c => c.selected && c.message) ? "Generate messages for selected customers first" : "Send emails to selected customers"}
                    >
                        {sendingEmails ? <Loader size={18} className="animate-spin" /> : <Mail size={18} />}
                        Send Emails
                    </button>

                    <button
                        onClick={downloadCSV}
                        disabled={analyzedCount === 0}
                        className="flex items-center gap-2 px-4 py-2 bg-white/10 hover:bg-white/20 rounded-lg font-medium disabled:opacity-30 disabled:cursor-not-allowed transition-colors"
                        title={analyzedCount === 0 ? "Run analysis first to export results" : "Export results to CSV"}
                    >
                        <Download size={18} /> Export
                    </button>
                </div>
            </div>

            {/* File Info */}
            {uploadedFile && (
                <div className="glass-panel rounded-xl p-4 flex items-center gap-3">
                    <CheckCircle className="text-green-400" size={20} />
                    <div>
                        <div className="font-medium text-white">{uploadedFile.name}</div>
                        <div className="text-sm text-slate-400">{customers.length} customers loaded</div>
                    </div>
                </div>
            )}

            {/* Customer Table */}
            <div className="glass-panel rounded-2xl overflow-hidden">
                <div className="overflow-x-auto">
                    <table className="w-full text-left">
                        <thead className="bg-white/5 text-slate-400">
                            <tr>
                                <th className="p-4 w-12">
                                    <input
                                        type="checkbox"
                                        onChange={(e) => handleSelectAll(e.target.checked)}
                                        checked={
                                            customers.length > 0 &&
                                            customers.every(c => c.selected)
                                        }
                                        className="w-4 h-4 rounded border-gray-600 bg-gray-700 text-blue-600 focus:ring-blue-500"
                                    />
                                </th>
                                <th className="p-4 text-left">Customer</th>
                                <th className="p-4 text-left">Email</th>
                                <th className="p-4 text-left">Country</th>
                                <th className="p-4 text-left">Risk Level</th>
                                <th className="p-4 text-left">Message</th>
                                <th className="p-4 text-left min-w-[150px]">Actions</th>
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-white/5">
                            {customers.length === 0 ? (
                                <tr>
                                    <td colSpan={7} className="p-8 text-center text-slate-500">
                                        Upload a CSV file to begin batch analysis
                                    </td>
                                </tr>
                            ) : (
                                customers.map(c => (
                                    <tr key={c.customer_id} className="hover:bg-white/5">
                                        <td className="p-4">
                                            <input
                                                type="checkbox"
                                                checked={c.selected || false}
                                                onChange={(e) => handleSelectCustomer(c.customer_id, e.target.checked)}
                                                className="w-4 h-4"
                                            />
                                        </td>
                                        <td className="p-4">
                                            <div className="font-medium text-white">{c.customer_name}</div>
                                            <div className="text-xs text-slate-400">ID: {c.customer_id}</div>
                                        </td>
                                        <td className="p-4 text-sm text-slate-300">{c.email}</td>
                                        <td className="p-4 text-sm text-slate-300">{c.country}</td>
                                        <td className="p-4">
                                            {c.risk_level ? (
                                                <span className={`px-2 py-1 rounded text-xs font-medium ${c.risk_level === 'High' ? 'bg-red-500/20 text-red-400' :
                                                    'bg-green-500/20 text-green-400'
                                                    }`}>
                                                    {c.risk_level.toUpperCase()}
                                                </span>
                                            ) : (
                                                <span className="text-slate-500 text-sm">Pending</span>
                                            )}
                                        </td>
                                        <td className="p-4">
                                            {c.message_generated ? (
                                                editingCustomerId === c.customer_id ? (
                                                    <div className="flex flex-col gap-2 min-w-[300px]">
                                                        <textarea
                                                            value={editedMessage}
                                                            onChange={(e) => setEditedMessage(e.target.value)}
                                                            className="bg-white/5 rounded p-2 text-sm text-white border border-white/10 resize-none h-32"
                                                        />
                                                        <div className="flex gap-2">
                                                            <button
                                                                onClick={() => handleSaveMessage(c.customer_id)}
                                                                className="flex-1 flex items-center justify-center gap-1 px-2 py-1 bg-green-600 hover:bg-green-500 rounded text-xs"
                                                            >
                                                                <Check size={14} /> Save
                                                            </button>
                                                            <button
                                                                onClick={() => setEditingCustomerId(null)}
                                                                className="px-2 py-1 bg-white/10 hover:bg-white/20 rounded text-xs"
                                                            >
                                                                <X size={14} />
                                                            </button>
                                                        </div>
                                                    </div>
                                                ) : (
                                                    <span className="flex items-center gap-1 text-green-400 text-sm">
                                                        <CheckCircle size={14} /> Generated
                                                    </span>
                                                )
                                            ) : (
                                                <span className="text-slate-500 text-sm">-</span>
                                            )}
                                        </td>
                                        <td className="p-4">
                                            {c.message && editingCustomerId !== c.customer_id && (
                                                <div className="flex gap-2">
                                                    <button
                                                        onClick={() => handleEditMessage(c.customer_id, c.message!)}
                                                        className="flex items-center gap-1 px-2 py-1 bg-white/10 hover:bg-white/20 rounded text-xs"
                                                        title="Edit Message"
                                                    >
                                                        <Edit2 size={14} />
                                                    </button>
                                                    <button
                                                        onClick={() => handleFutureFeature('Send SMS')}
                                                        className="flex items-center gap-1 px-2 py-1 bg-blue-500/20 text-blue-400 hover:bg-blue-500/30 rounded text-xs"
                                                        title="Send SMS"
                                                    >
                                                        SMS
                                                    </button>
                                                    <button
                                                        onClick={() => handleFutureFeature('Schedule Meeting')}
                                                        className="flex items-center gap-1 px-2 py-1 bg-purple-500/20 text-purple-400 hover:bg-purple-500/30 rounded text-xs"
                                                        title="Schedule Meeting"
                                                    >
                                                        Meeting
                                                    </button>
                                                </div>
                                            )}
                                        </td>
                                    </tr>
                                ))
                            )}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    );
}
