import Link from "next/link";

export default function Home() {
  return (
    <main className="min-h-screen flex flex-col items-center justify-center px-4">
      <div className="max-w-2xl w-full text-center">
        {/* Icon */}
        <div className="text-6xl mb-6">✈️</div>

        {/* Headline */}
        <h1 className="text-4xl font-bold text-gray-900 mb-4">
          Free Travel Assistant
        </h1>
        <p className="text-lg text-gray-600 mb-2">
          Ask anything about traveling for free or on a tight budget.
        </p>
        <p className="text-sm text-gray-400 mb-10">
          Powered by a curated knowledge base from top free-travel experts.
        </p>

        {/* CTA */}
        <Link
          href="/chat"
          className="inline-block bg-teal-600 hover:bg-teal-700 text-white font-semibold text-lg px-8 py-4 rounded-xl transition-colors"
        >
          Start Chatting — it&apos;s free
        </Link>

        {/* Feature highlights */}
        <div className="mt-16 grid grid-cols-1 sm:grid-cols-3 gap-6 text-left">
          <div className="bg-white rounded-xl p-5 shadow-sm border border-gray-100">
            <div className="text-2xl mb-2">🏡</div>
            <h3 className="font-semibold text-gray-800 mb-1">Free Accommodation</h3>
            <p className="text-sm text-gray-500">
              Work exchange, house-sitting, couchsurfing, and more.
            </p>
          </div>
          <div className="bg-white rounded-xl p-5 shadow-sm border border-gray-100">
            <div className="text-2xl mb-2">✈️</div>
            <h3 className="font-semibold text-gray-800 mb-1">Free Flights</h3>
            <p className="text-sm text-gray-500">
              Miles, reward cards, overbooking vouchers, error fares.
            </p>
          </div>
          <div className="bg-white rounded-xl p-5 shadow-sm border border-gray-100">
            <div className="text-2xl mb-2">💼</div>
            <h3 className="font-semibold text-gray-800 mb-1">Earn While Traveling</h3>
            <p className="text-sm text-gray-500">
              Freelancing, travel jobs, teaching English, and blogging.
            </p>
          </div>
        </div>
      </div>
    </main>
  );
}
