import BestSellers from "@/components/best-sellers";
import Collections from "@/components/collections";
import FeaturedProductsDeferred from "@/components/FeaturedProductsDeferred";
import TrendingProductsDeferred from "@/components/TrendingProductsDeferred";
import LandingHero from "@/components/LandingHero";
import NewnessSection from "@/components/NewnessSection";
import SpringCollection from "@/components/SpringCollection";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL || "https://api.karakoreanbeauty.com/shop";
const API_ORIGIN = API_BASE_URL.replace(/\/shop\/?$/, "");
const REVALIDATE = 300;

type HomeBanner = {
  id: number;
  name: string;
  image: string | null;
  image_alt?: string | null;
};

async function fetchHomeBanner(): Promise<HomeBanner | null> {
  try {
    const res = await fetch(`${API_ORIGIN}/shop/api/banner/`, {
      next: { revalidate: REVALIDATE, tags: ["banner"] },
    });
    if (!res.ok) return null;
    const data = await res.json();
    if (!Array.isArray(data)) return null;
    return (
      data.find(
        (item) => typeof item?.image === "string" && item.image.trim() !== ""
      ) ?? null
    );
  } catch {
    return null;
  }
}

export default async function Home() {
  // Resolved at build/ISR time: an uploaded banner image wins, otherwise the
  // default "glow like / never before" hero is rendered.
  const banner = await fetchHomeBanner();

  return (
    <>
      <LandingHero
        bannerImage={banner?.image}
        bannerAlt={banner?.image_alt || banner?.name}
      />

      <main>
        <FeaturedProductsDeferred />
        {/* Collections Section */}
        <div className=" py-10 mt-0 md:py-20 mdLmt-10">
          <BestSellers />
        </div>
        <Collections />
        <TrendingProductsDeferred />
        <NewnessSection />
        <SpringCollection />
      </main>
    </>
  );
}
