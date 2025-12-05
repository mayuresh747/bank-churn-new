import { motion } from 'framer-motion';
import { Bot, HeartPulse, Link, Gamepad2, CrystalBall, Sparkles } from 'lucide-react';

export function FutureScopes() {
  const possibilities = [
    {
      title: "Hyper-Personalized Retention AI",
      description: "Generative AI that creates unique, on-the-fly video messages from bank managers addressing specific customer concerns, offering tailored financial products based on real-time spending habits.",
      icon: <Bot size={32} className="text-blue-400" />,
      color: "from-blue-500 to-cyan-500"
    },
    {
      title: "Biometric Sentiment Analysis",
      description: "Integration with mobile app biometrics to detect stress levels during transactions. If frustration is detected, the system automatically routes the user to a priority support agent or offers a fee waiver.",
      icon: <HeartPulse size={32} className="text-red-400" />,
      color: "from-red-500 to-pink-500"
    },
    {
      title: "Blockchain Loyalty Token",
      description: "A decentralized loyalty program where churn-risk customers are rewarded with 'BankCoins' for tenure milestones, which can be traded or redeemed for lower interest rates or third-party services.",
      icon: <Link size={32} className="text-purple-400" />,
      color: "from-purple-500 to-indigo-500"
    },
    {
      title: "Gamified Financial Health",
      description: "Turning account management into an RPG. Customers 'level up' their financial health score to unlock lower fees. High-risk customers get special 'quests' to improve their standing and earn rewards.",
      icon: <Gamepad2 size={32} className="text-green-400" />,
      color: "from-green-500 to-emerald-500"
    },
    {
      title: "Predictive Life-Event Engine",
      description: "Using open banking API to detect life events (e.g., wedding deposits, baby registries) before they happen, proactively adjusting credit limits or offering relevant insurance products to prevent churn.",
      icon: <CrystalBall size={32} className="text-yellow-400" />,
      color: "from-yellow-500 to-orange-500"
    }
  ];

  return (
    <div className="space-y-8 pb-12">
      <div className="text-center space-y-4">
        <motion.div
          initial={{ scale: 0.5, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          className="inline-block p-3 rounded-full bg-gradient-to-r from-blue-600 to-purple-600 mb-4"
        >
          <Sparkles size={32} className="text-white" />
        </motion.div>
        <h2 className="text-4xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-purple-400">
          Future of Churn Prevention
        </h2>
        <p className="text-slate-400 max-w-2xl mx-auto text-lg">
          Exploring the next frontier of customer retention with cutting-edge technologies and innovative strategies.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {possibilities.map((item, index) => (
          <motion.div
            key={index}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.1 }}
            className="glass-panel rounded-3xl p-8 hover:bg-white/5 transition-colors border border-white/5 hover:border-white/10 group"
          >
            <div className={`w-16 h-16 rounded-2xl bg-gradient-to-br ${item.color} p-0.5 mb-6 group-hover:scale-110 transition-transform`}>
              <div className="w-full h-full bg-slate-900 rounded-2xl flex items-center justify-center">
                {item.icon}
              </div>
            </div>
            <h3 className="text-xl font-bold text-white mb-3">{item.title}</h3>
            <p className="text-slate-400 leading-relaxed">
              {item.description}
            </p>
          </motion.div>
        ))}
      </div>
    </div>
  );
}
