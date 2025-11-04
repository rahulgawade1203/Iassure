import Link from "next/link";
import { fetchProductCollections } from "@/lib/products";
import { unstable_noStore as noStore } from "next/cache";

const sections = [
  { key: "books", title: "Books", type: "product" },
  { key: "hmProducts", title: "H&M New Arrivals", type: "product" },
  { key: "pngProducts", title: "PNG Jewellery", type: "product" },
  { key: "kidocodeCourses", title: "KidoCode Courses", type: "course" },
];

const fallbackProductImage =
  "https://images.unsplash.com/photo-1503602642458-232111445657?auto=format&fit=crop&w=600&q=60";

const fallbackCourseIcon =
  "https://images.unsplash.com/photo-1584697964403-eebf9d22b47e?auto=format&fit=crop&w=240&q=60";

export default async function Home() {
  noStore();
  const data = await fetchProductCollections();

  return (
    <div className="min-h-screen bg-slate-100 py-12">
      <main className="mx-auto flex w-full max-w-6xl flex-col gap-12 px-4 sm:px-6 lg:px-8">
        <header className="space-y-4 text-center">
          <h1 className="text-3xl font-bold tracking-tight text-slate-900 sm:text-4xl">
            Trending Collections
          </h1>
          <p className="text-base text-slate-600">
            Explore curated picks across books, fashion, and jewellery. Each card links directly to the product page for quick access.
          </p>
        </header>

        {sections.map(({ key, title, type }) => {
          const items = data[key] ?? [];

          return (
            <section key={key} className="space-y-6">
              <div className="flex items-center justify-between">
                <h2 className="text-2xl font-semibold text-slate-900">{title}</h2>
                <span className="text-sm text-slate-500">
                  {items.length} item{items.length === 1 ? "" : "s"}
                </span>
              </div>

              {items.length === 0 ? (
                <p className="text-sm text-slate-500">No products available right now. Check back soon.</p>
              ) : type === "course" ? (
                <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
                  {items.map((item) => {
                    const courseUrl = item.url?.trim() || "https://www.kidocode.com/degrees/technology";

                    return (
                      <article
                        key={item.id}
                        className="flex h-full flex-col gap-5 overflow-hidden rounded-2xl border border-slate-200 bg-white p-6 shadow-sm transition hover:shadow-md"
                      >
                        <div className="flex items-start gap-4">
                          <div className="flex h-14 w-14 shrink-0 items-center justify-center overflow-hidden rounded-full bg-slate-100">
                            <img
                              src={item.image || fallbackCourseIcon}
                              alt={item.title}
                              className="h-full w-full object-contain"
                              loading="lazy"
                            />
                          </div>

                          <div className="space-y-1">
                            {item.sectionTitle ? (
                              <span className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                                {item.sectionTitle}
                              </span>
                            ) : null}
                            <h3 className="text-lg font-semibold text-slate-900">{item.title}</h3>
                          </div>
                        </div>

                        <p className="text-sm leading-relaxed text-slate-600">{item.description}</p>

                        <div className="mt-auto">
                          <Link
                            href={courseUrl}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="inline-flex items-center justify-center rounded-full bg-slate-900 px-4 py-2 text-sm font-medium text-white transition hover:bg-slate-700"
                          >
                            Explore Course
                          </Link>
                        </div>
                      </article>
                    );
                  })}
                </div>
              ) : (
                <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
                  {items.map((item) => {
                    const displayPrice = item.price?.trim() || "Price unavailable";
                    const priceAvailable = Boolean(item.price?.trim());
                    const productUrl = item.url?.trim() || "#";

                    return (
                      <article
                        key={item.id}
                        className="flex h-full flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm transition hover:shadow-md"
                      >
                        <div className="relative h-52 w-full overflow-hidden bg-slate-200">
                          <img
                            src={item.image || fallbackProductImage}
                            alt={item.title}
                            className="h-full w-full object-cover transition-transform duration-300 hover:scale-105"
                            loading="lazy"
                          />
                        </div>

                        <div className="flex flex-1 flex-col gap-4 p-5">
                          <div className="space-y-2">
                            <h3 className="text-lg font-semibold text-slate-900">{item.title}</h3>
                            <p
                              className={`text-sm font-medium ${priceAvailable ? "text-emerald-600" : "text-slate-500"}`}
                            >
                              Price: {displayPrice}
                            </p>
                            <p className="text-xs text-slate-500 break-all">URL: {productUrl}</p>
                          </div>

                          <div className="mt-auto">
                            <Link
                              href={productUrl}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="inline-flex items-center justify-center rounded-full bg-slate-900 px-4 py-2 text-sm font-medium text-white transition hover:bg-slate-700"
                            >
                              View Product
                            </Link>
                          </div>
                        </div>
                      </article>
                    );
                  })}
                </div>
              )}
            </section>
          );
        })}
      </main>
    </div>
  );
}
