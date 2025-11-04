import { NextResponse } from "next/server";
import { fetchProductCollections } from "@/lib/products";

export async function GET() {
  try {
    const data = await fetchProductCollections();
    return NextResponse.json(data, {
      status: 200,
    });
  } catch (error) {
    console.error("/api/products error", error);
    return NextResponse.json(
      { message: "Failed to load products" },
      { status: 500 }
    );
  }
}
