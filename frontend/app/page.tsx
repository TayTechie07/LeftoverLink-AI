
"use client";

import DonationForm from "./DonationForm";

const steps = [
  {
    number: "01",
    title: "Share surplus food",
    description:
      "Restaurants, caterers and event organizers submit details about their available surplus food.",
  },
  {
    number: "02",
    title: "AI checks food safety",
    description:
      "The system evaluates the submitted food information using predefined safety rules.",
  },
  {
    number: "03",
    title: "Find nearby receivers",
    description:
      "The agent identifies suitable nearby community kitchens and food support organizations.",
  },
  {
    number: "04",
    title: "Coordinate the donation",
    description:
      "Receiver responses help determine the next step for the donation and its pickup.",
  },
];

const features = [
  {
    icon: "✦",
    title: "AI-powered decisions",
    description:
      "An agentic workflow coordinates food safety assessment and receiver matching.",
  },
  {
    icon: "⌖",
    title: "Location-based matching",
    description:
      "Find suitable food receivers based on their location and available capacity.",
  },
  {
    icon: "♡",
    title: "Social impact",
    description:
      "Help redirect surplus food towards people and communities who need it.",
  },
];

export default function Home() {
  return (
    <main className="min-h-screen bg-[#f8faf5] text-[#193b2b]">
      {/* Navigation */}
      <nav className="mx-auto flex max-w-7xl items-center justify-between px-6 py-5 lg:px-10">
        <a href="#" className="flex items-center gap-2">
          <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#245c3e] text-xl text-white">
            ♻
          </span>
          <span className="text-xl font-bold tracking-tight">
            LeftoverLink<span className="text-[#6b9b63]">.</span>
          </span>
        </a>

        <div className="hidden items-center gap-8 text-sm font-medium text-[#52675a] md:flex">
          <a href="#how-it-works" className="transition hover:text-[#245c3e]">
            How it works
          </a>
          <a href="#features" className="transition hover:text-[#245c3e]">
            Features
          </a>
          <a href="#donate" className="transition hover:text-[#245c3e]">
            Donate food
          </a>
        </div>

        <a
          href="#donate"
          className="rounded-full bg-[#245c3e] px-5 py-3 text-sm font-semibold text-white transition hover:bg-[#19472e]"
        >
          Start a donation →
        </a>
      </nav>

      {/* Hero */}
      <section className="relative overflow-hidden px-6 pb-20 pt-16 lg:px-10 lg:pb-28 lg:pt-24">
        <div className="absolute -right-20 top-10 h-72 w-72 rounded-full bg-[#dcebd8] opacity-60 blur-3xl" />
        <div className="absolute -left-20 bottom-0 h-64 w-64 rounded-full bg-[#e9ead1] opacity-50 blur-3xl" />

        <div className="relative mx-auto grid max-w-7xl items-center gap-14 lg:grid-cols-2">
          <div>
            <div className="mb-7 inline-flex items-center gap-2 rounded-full border border-[#d9e7d7] bg-white px-4 py-2 text-xs font-semibold uppercase tracking-[0.15em] text-[#47734e]">
              <span className="h-2 w-2 rounded-full bg-[#6b9b63]" />
              AI-powered food rescue
            </div>

            <h1 className="max-w-2xl text-5xl font-bold leading-[1.12] tracking-tight sm:text-6xl lg:text-7xl">
              Good food
              <br />
              deserves a
              <span className="text-[#6b9b63]"> second chance.</span>
            </h1>

            <p className="mt-7 max-w-xl text-lg leading-8 text-[#647568]">
              Connecting surplus food with communities in need through
              intelligent food safety assessment, AI-powered matching and
              donation coordination.
            </p>

            <div className="mt-9 flex flex-wrap gap-4">
              <a
                href="#donate"
                className="rounded-full bg-[#245c3e] px-7 py-4 text-sm font-semibold text-white shadow-lg shadow-[#245c3e]/10 transition hover:-translate-y-0.5 hover:bg-[#19472e]"
              >
                Donate surplus food →
              </a>

              <a
                href="#how-it-works"
                className="rounded-full border border-[#cbd9cb] bg-white px-7 py-4 text-sm font-semibold text-[#345b40] transition hover:bg-[#edf4eb]"
              >
                Explore how it works
              </a>
            </div>

            <div className="mt-12 flex flex-wrap gap-x-10 gap-y-5 border-t border-[#dce5d9] pt-7">
              <div>
                <p className="text-2xl font-bold">AI</p>
                <p className="mt-1 text-xs text-[#7a8a7c]">
                  Agentic workflow
                </p>
              </div>
              <div>
                <p className="text-2xl font-bold">Smart</p>
                <p className="mt-1 text-xs text-[#7a8a7c]">
                  Receiver matching
                </p>
              </div>
              <div>
                <p className="text-2xl font-bold">Impact</p>
                <p className="mt-1 text-xs text-[#7a8a7c]">
                  Community focused
                </p>
              </div>
            </div>
          </div>

          {/* Hero visual */}
          <div className="relative mx-auto w-full max-w-lg">
            <div className="absolute -inset-5 rounded-[3rem] bg-[#dcebd8] opacity-70 blur-2xl" />

            <div className="relative overflow-hidden rounded-[2rem] border border-[#dce7d8] bg-white p-5 shadow-2xl shadow-[#254d32]/10 sm:p-8">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs font-semibold uppercase tracking-[0.16em] text-[#78917b]">
                    The bigger picture
                  </p>
                  <h2 className="mt-2 text-xl font-bold">
                    From surplus to support
                  </h2>
                </div>
                <span className="rounded-full bg-[#e9f3e6] px-3 py-2 text-xs font-semibold text-[#46734a]">
                  AI workflow
                </span>
              </div>

              <div className="mt-8 space-y-4">
                <div className="rounded-2xl bg-[#f4f7f1] p-5">
                  <div className="flex items-center gap-4">
                    <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-[#e0ead9] text-2xl">
                      🍱
                    </div>
                    <div>
                      <p className="font-bold">Surplus food</p>
                      <p className="mt-1 text-sm text-[#7b8b7c]">
                        Food donation submitted
                      </p>
                    </div>
                    <span className="ml-auto text-[#6b9b63]">●</span>
                  </div>
                </div>

                <div className="flex justify-center text-xl text-[#8ba889]">
                  ↓
                </div>

                <div className="rounded-2xl border border-[#dce9d9] p-5">
                  <div className="flex items-center gap-4">
                    <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-[#edf4e9] text-2xl">
                      🤖
                    </div>
                    <div>
                      <p className="font-bold">AI agent</p>
                      <p className="mt-1 text-sm text-[#7b8b7c]">
                        Safety assessment and matching
                      </p>
                    </div>
                    <span className="ml-auto text-xs font-semibold text-[#56875b]">
                      Processing
                    </span>
                  </div>
                </div>

                <div className="flex justify-center text-xl text-[#8ba889]">
                  ↓
                </div>

                <div className="rounded-2xl bg-[#245c3e] p-5 text-white">
                  <div className="flex items-center gap-4">
                    <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-white/15 text-2xl">
                      🏡
                    </div>
                    <div>
                      <p className="font-bold">Community receivers</p>
                      <p className="mt-1 text-sm text-white/70">
                        Suitable organizations identified
                      </p>
                    </div>
                    <span className="ml-auto text-xl">♡</span>
                  </div>
                </div>
              </div>

              <p className="mt-6 text-center text-xs text-[#849185]">
                Intelligent coordination for a meaningful impact.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* How it works */}
      <section
        id="how-it-works"
        className="bg-white px-6 py-20 lg:px-10 lg:py-24"
      >
        <div className="mx-auto max-w-7xl">
          <div className="mx-auto max-w-2xl text-center">
            <p className="text-xs font-bold uppercase tracking-[0.2em] text-[#6b9b63]">
              Simple process, meaningful impact
            </p>
            <h2 className="mt-4 text-3xl font-bold tracking-tight sm:text-4xl">
              How LeftoverLink works
            </h2>
            <p className="mt-4 leading-7 text-[#738176]">
              A structured AI-powered workflow that helps move surplus food
              towards suitable community receivers.
            </p>
          </div>

          <div className="mt-14 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
            {steps.map((step) => (
              <div
                key={step.number}
                className="rounded-3xl border border-[#e5ebe1] bg-[#fbfcf9] p-7 transition hover:-translate-y-1 hover:shadow-lg hover:shadow-[#254d32]/5"
              >
                <p className="text-sm font-bold tracking-widest text-[#82a67b]">
                  {step.number}
                </p>
                <h3 className="mt-6 text-lg font-bold">{step.title}</h3>
                <p className="mt-3 text-sm leading-7 text-[#758176]">
                  {step.description}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Features */}
      <section id="features" className="px-6 py-20 lg:px-10 lg:py-24">
        <div className="mx-auto max-w-7xl">
          <div className="max-w-2xl">
            <p className="text-xs font-bold uppercase tracking-[0.2em] text-[#6b9b63]">
              Built with purpose
            </p>
            <h2 className="mt-4 text-3xl font-bold tracking-tight sm:text-4xl">
              More than a food donation platform.
            </h2>
            <p className="mt-4 leading-7 text-[#738176]">
              Combining AI engineering with a real-world problem to make food
              rescue coordination more intelligent.
            </p>
          </div>

          <div className="mt-12 grid gap-6 md:grid-cols-3">
            {features.map((feature) => (
              <div
                key={feature.title}
                className="rounded-3xl border border-[#dfe8dc] bg-white p-8"
              >
                <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-[#eaf2e6] text-2xl text-[#47734e]">
                  {feature.icon}
                </div>
                <h3 className="mt-6 text-xl font-bold">{feature.title}</h3>
                <p className="mt-3 leading-7 text-[#758176]">
                  {feature.description}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Donation form */}
      <section
        id="donate"
        className="bg-[#eaf1e6] px-4 py-20 sm:px-6 lg:px-10 lg:py-24"
      >
        <div className="mx-auto max-w-7xl">
          <div className="mx-auto mb-12 max-w-2xl text-center">
            <p className="text-xs font-bold uppercase tracking-[0.2em] text-[#6b9b63]">
              Make a difference
            </p>
            <h2 className="mt-4 text-3xl font-bold tracking-tight sm:text-4xl">
              Submit a food donation
            </h2>
            <p className="mt-4 leading-7 text-[#738176]">
              Provide the food details below. LeftoverLink will assess the
              submission and identify suitable receivers.
            </p>
          </div>

          <DonationForm />
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-[#193b2b] px-6 py-10 text-white lg:px-10">
        <div className="mx-auto flex max-w-7xl flex-col justify-between gap-6 sm:flex-row sm:items-center">
          <div>
            <p className="text-xl font-bold">
              LeftoverLink<span className="text-[#a4c69a]">.</span>
            </p>
            <p className="mt-2 text-sm text-white/60">
              Connecting surplus food with communities in need.
            </p>
          </div>

          <p className="text-sm text-white/50">
            AI-powered food rescue platform · 2026
          </p>
        </div>
      </footer>
    </main>
  );
}
