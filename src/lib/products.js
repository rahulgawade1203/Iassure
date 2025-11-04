import clientPromise from "./mongo";

const DEFAULT_DB_NAME = "scraped_data";

const coerceId = (id) => (typeof id === "object" && id !== null ? id.toString() : `${id}`);

const fallbackTitle = (doc, idx, prefix) => {
  if (doc?.name) return doc.name;
  if (doc?.title) return doc.title;
  if (doc?.url) {
    try {
      const url = new URL(doc.url);
      const parts = url.pathname.split("/").filter(Boolean);
      if (parts.length) {
        return parts[parts.length - 1]
          .replace(/[-_]+/g, " ")
          .replace(/\s+/g, " ")
          .trim()
          .replace(/\b\w/g, (c) => c.toUpperCase());
      }
    } catch (error) {
      // ignore invalid URL
    }
  }
  return `${prefix} ${idx + 1}`;
};

export async function fetchProductCollections() {
  const client = await clientPromise;
  const dbName = process.env.DB_NAME || DEFAULT_DB_NAME;
  const db = client.db(dbName);

  const [booksDocs, hmDocs, pngDocs, kidocodeDocs] = await Promise.all([
    db.collection("books").find({}).limit(20).toArray(),
    db.collection("hm_products").find({}).limit(20).toArray(),
    db.collection("png_products").find({}).limit(20).toArray(),
    db.collection("kidocode_electronics").find({}).limit(20).toArray(),
  ]);

  const books = booksDocs.map((doc, idx) => ({
    id: coerceId(doc._id ?? idx),
    title: fallbackTitle(doc, idx, "Book"),
    image: doc.image || "",
    url: doc.url || "",
    price: doc.price || "",
  }));

  const hmProducts = hmDocs.map((doc, idx) => ({
    id: coerceId(doc._id ?? idx),
    title: doc.name || fallbackTitle(doc, idx, "H&M Product"),
    image: doc.image || "",
    url: doc.url || "",
    price: doc.price || "",
  }));

  const pngProducts = pngDocs.map((doc, idx) => ({
    id: coerceId(doc._id ?? idx),
    title: doc.name || fallbackTitle(doc, idx, "PNG Jewellery Product"),
    image: doc.image || "",
    url: doc.url || "",
    price: doc.price || "",
  }));

  const kidocodeCourses = kidocodeDocs.map((doc, idx) => ({
    id: coerceId(doc._id ?? idx),
    title: doc.name || fallbackTitle(doc, idx, "KidoCode Course"),
    sectionTitle: doc.section_title || "",
    description: doc.description || "",
    image: doc.icon || "",
    url: doc.url || "https://www.kidocode.com/degrees/technology",
  }));

  return {
    books,
    hmProducts,
    pngProducts,
    kidocodeCourses,
  };
}
