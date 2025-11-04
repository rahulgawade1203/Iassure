"use client";

import Link from "next/link";
import { useState, useEffect } from "react";

const sections = [
  { key: "books", title: "Books", icon: "📚", type: "product" },
 
  { key: "kidocodeCourses", title: "Courses", icon: "🎓", type: "course" },
   { key: "hmProducts", title: "H&M Fashion", icon: "👗", type: "product" },
  { key: "pngProducts", title: "Jewellery", icon: "💎", type: "product" },
];

const fallbackProductImage =
  "https://images.unsplash.com/photo-1503602642458-232111445657?auto=format&fit=crop&w=600&q=60";

const fallbackCourseIcon =
  "https://images.unsplash.com/photo-1584697964403-eebf9d22b47e?auto=format&fit=crop&w=240&q=60";

export default function Home() {
  const [activeTab, setActiveTab] = useState("books");
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadData() {
      try {
        const response = await fetch("/api/products");
        const result = await response.json();
        setData(result);
      } catch (error) {
        console.error("Failed to fetch products:", error);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  const activeSection = sections.find((s) => s.key === activeTab);
  const items = data?.[activeTab] ?? [];

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-50">
      <main className="mx-auto w-full max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
        {/* Header */}
        <header className="mb-10 text-center space-y-3">
          <h1 className="text-4xl font-bold bg-gradient-to-r from-indigo-600 to-purple-600 bg-clip-text text-transparent sm:text-5xl">
           Scraped Data
          </h1>
          <p className="text-lg text-slate-600 max-w-2xl mx-auto">
            Discover curated picks across books, fashion, jewellery, and courses
          </p>
        </header>

        {/* Tab Navigation */}
        <div className="mb-8">
          <div className="flex flex-wrap gap-3 justify-center">
            {sections.map((section) => {
              const isActive = activeTab === section.key;
              const itemCount = data?.[section.key]?.length ?? 0;

              return (
                <button
                  key={section.key}
                  onClick={() => setActiveTab(section.key)}
                  className={`group relative flex items-center gap-3 rounded-xl px-6 py-3.5 font-semibold transition-all duration-200 ${
                    isActive
                      ? "bg-gradient-to-r from-indigo-600 to-purple-600 text-white shadow-lg shadow-indigo-500/30 scale-105"
                      : "bg-white text-slate-700 hover:bg-slate-50 hover:shadow-md border border-slate-200"
                  }`}
                >
                  <span className="text-2xl">{section.icon}</span>
                  <div className="flex flex-col items-start">
                    <span className="text-sm">{section.title}</span>
                    <span className={`text-xs ${isActive ? "text-indigo-200" : "text-slate-500"}`}>
                      {itemCount} items
                    </span>
                  </div>
                  {isActive && (
                    <div className="absolute -bottom-1 left-1/2 h-1 w-1/2 -translate-x-1/2 rounded-t-full bg-white"></div>
                  )}
                </button>
              );
            })}
          </div>
        </div>

        {/* Content Area */}
        <div className="rounded-2xl bg-white/80 backdrop-blur-sm p-8 shadow-xl border border-slate-200">
          {loading ? (
            <div className="flex items-center justify-center py-20">
              <div className="space-y-4 text-center">
                <div className="h-12 w-12 mx-auto animate-spin rounded-full border-4 border-indigo-600 border-t-transparent"></div>
                <p className="text-slate-600">Loading amazing products...</p>
              </div>
            </div>
          ) : items.length === 0 ? (
            <div className="py-20 text-center space-y-4">
              <div className="text-6xl">📭</div>
              <p className="text-xl font-semibold text-slate-700">No items available</p>
              <p className="text-slate-500">Check back soon for new {activeSection?.title.toLowerCase()}!</p>
            </div>
          ) : activeSection?.type === "course" ? (
            <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
              {items.map((item) => {
                const courseUrl = item.url?.trim() || "https://www.kidocode.com/degrees/technology";

                return (
                  <article
                    key={item.id}
                    className="group flex h-full flex-col gap-5 overflow-hidden rounded-2xl border-2 border-slate-200 bg-gradient-to-br from-white to-slate-50 p-6 shadow-md transition-all duration-300 hover:shadow-2xl hover:scale-[1.02] hover:border-indigo-400"
                  >
                    <div className="flex items-start gap-4">
                      <div className="flex h-16 w-16 shrink-0 items-center justify-center overflow-hidden rounded-2xl bg-gradient-to-br from-indigo-100 to-purple-100 shadow-inner">
                        <img
                          src={item.image || fallbackCourseIcon}
                          alt={item.title}
                          className="h-full w-full object-contain p-2"
                          loading="lazy"
                        />
                      </div>

                      <div className="space-y-1 flex-1">
                        {item.sectionTitle && (
                          <span className="text-xs font-bold uppercase tracking-wider text-indigo-600">
                            {item.sectionTitle}
                          </span>
                        )}
                        <h3 className="text-lg font-bold text-slate-900 group-hover:text-indigo-600 transition-colors">
                          {item.title}
                        </h3>
                      </div>
                    </div>

                    <p className="text-sm leading-relaxed text-slate-600 flex-1">{item.description}</p>

                    <Link
                      href={courseUrl}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-flex items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-indigo-600 to-purple-600 px-5 py-2.5 text-sm font-semibold text-white shadow-md transition-all hover:shadow-lg hover:scale-105"
                    >
                      <span>Explore Course</span>
                      <span className="text-lg">→</span>
                    </Link>
                  </article>
                );
              })}
            </div>
          ) : (
            <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
              {items.map((item) => {
                const displayPrice = item.price?.trim() || "Price unavailable";
                const priceAvailable = Boolean(item.price?.trim());
                const productUrl = item.url?.trim() || "#";

                return (
                  <article
                    key={item.id}
                    className="group flex h-full flex-col overflow-hidden rounded-2xl border-2 border-slate-200 bg-white shadow-md transition-all duration-300 hover:shadow-2xl hover:scale-[1.02] hover:border-indigo-400"
                  >
                    <div className="relative h-56 w-full overflow-hidden bg-gradient-to-br from-slate-100 to-slate-200">
                      <img
                        src={item.image || fallbackProductImage}
                        alt={item.title}
                        className="h-full w-full object-cover transition-transform duration-500 group-hover:scale-110"
                        loading="lazy"
                      />
                      <div className="absolute inset-0 bg-gradient-to-t from-black/20 to-transparent opacity-0 group-hover:opacity-100 transition-opacity"></div>
                    </div>

                    <div className="flex flex-1 flex-col gap-4 p-5">
                      <div className="space-y-2 flex-1">
                        <h3 className="text-lg font-bold text-slate-900 line-clamp-2 group-hover:text-indigo-600 transition-colors">
                          {item.title}
                        </h3>
                        <div className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-sm font-semibold ${
                          priceAvailable 
                            ? "bg-emerald-50 text-emerald-700 border border-emerald-200" 
                            : "bg-slate-100 text-slate-600 border border-slate-200"
                        }`}>
                          <span>{priceAvailable ? "💰" : "ℹ️"}</span>
                          <span>{displayPrice}</span>
                        </div>
                      </div>

                      <Link
                        href={productUrl}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-flex items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-slate-800 to-slate-900 px-5 py-2.5 text-sm font-semibold text-white shadow-md transition-all hover:shadow-lg hover:scale-105"
                      >
                        <span>View Product</span>
                        <span className="text-lg">→</span>
                      </Link>
                    </div>
                  </article>
                );
              })}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
