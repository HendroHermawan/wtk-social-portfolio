#!/usr/bin/env python3
"""Build 1-to-1 Pure-Visual Full-Bleed Instagram Feed & Carousel packs for ALL 28 Website-WTK projects.

Follows the updated `wtk-website-portfolio-social` skill (v2 — Pure Visual + Tactile Studio Mockups, Rp 0):
- ZERO overlay text, ZERO pills, ZERO buttons, ZERO progress dots, ZERO boxed frames.
- 100% full-bleed edge-to-edge visuals (1080x1350 4:5 Portrait or 1080x1080 1:1 Square).
- Flat/non-mockup sheets (calendars, promo cards, signage plaques, decal art, collateral boards)
  are automatically staged into photorealistic sunlit travertine / walnut / dark-slate studio mockups.
- Wide 16:9 booths & stages become Seamless 2-Slide Full-Bleed Panoramas (Left + Right 1080x1350).
- All storytelling, credits, deliverables, Website-WTK deep link, and DM CTA live in READY_TO_COPY.txt.
"""

from __future__ import annotations

import base64
import io
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from PIL import Image, ImageEnhance, ImageFilter
from playwright.sync_api import sync_playwright

WORKSPACE = Path("/home/antigravity")
WEBSITE_REPO = WORKSPACE / "HendroHermawan/Website-WTK"
PORTFOLIO_REPO = WORKSPACE / "HendroHermawan/wtk-social-portfolio"
WEBSITE_BASE_URL = "https://website-wtk.vercel.app/work"
RAW_BASE_URL = "https://raw.githubusercontent.com/HendroHermawan/wtk-social-portfolio/main"

# Curated 100% factual Indonesian copy per Website-WTK project slug
ID_COPY: dict[str, dict[str, Any]] = {
    "bni-loyalty-golf-tournament": {
        "brief_id": "PT Warna Timur Kreasindo merancang sistem identitas acara yang utuh untuk BNI Asset Management Golf Tournament 2022 di Sentul Highlands Golf Club—menyatukan curved backdrop, meja registrasi, polo & apparel, hingga merchandise eksklusif peserta.",
        "cta_kw": "EVENT",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#EventBranding", "#BNIAssetManagement", "#GolfTournament", "#BrandIdentity", "#PortfolioWTK"],
    },
    "birdie-exhibition-booth-commercial-photography": {
        "brief_id": "Untuk koleksi urban backpack Birdie, PT Warna Timur Kreasindo menghadirkan booth pameran 3×3m, pop-up activation counter, serta seri fotografi lifestyle komersial yang digunakan untuk lookbook, pameran, dan kampanye digital.",
        "cta_kw": "BOOTH",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#ExhibitionBooth", "#CommercialPhotography", "#Lookbook", "#ProductPhotography", "#PortfolioWTK"],
    },
    "pt-masmindo-dwi-area-corporate-identity": {
        "brief_id": "PT Warna Timur Kreasindo membangun implementasi identitas visual menyeluruh untuk PT Masmindo Dwi Area (MDA)—mencakup wall signage lobi, booth pameran, sistem media sosial, stationery eksekutif, perlengkapan safety, dan livery kendaraan operasional.",
        "cta_kw": "BRAND",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#CorporateIdentity", "#MiningBranding", "#FleetBranding", "#ExhibitionDesign", "#PortfolioWTK"],
    },
    "one-six-two-brand-identity-apparel": {
        "brief_id": "Untuk ONE SIX TWO, WTK merancang sistem identitas streetwear yang berani—diterapkan pada signage gedung, emblem emboss, kampanye media sosial, grafis apparel, papan skateboard, hingga packaging dan lakban bermerek.",
        "cta_kw": "BRAND",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#BrandIdentity", "#StreetwearBranding", "#PackagingDesign", "#SocialCampaign", "#PortfolioWTK"],
    },
    "aspgi-golf-superintendent-seminar-identity": {
        "brief_id": "WTK dipercaya menangani identitas visual acara Asosiasi Superintendent Padang Golf Indonesia (ASPGI), mencakup backdrop panggung ballroom, buku prosiding, sertifikat, brosur, topi, apparel, tote bag, serta lanyard peserta resmi.",
        "cta_kw": "EVENT",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#EventIdentity", "#StageBackdrop", "#CorporateEvent", "#PrintCollateral", "#PortfolioWTK"],
    },
    "pdam-tirta-pakuan-corporate-calendars": {
        "brief_id": "PT Warna Timur Kreasindo merancang Kalender Meja 20×20 cm dan Kalender Dinding dwi-bulanan 40×60 cm untuk PDAM Tirta Pakuan Kota Bogor—memadukan pemotretan editorial tim, olahan visual cat air, dan tata letak siap cetak.",
        "cta_kw": "EDITORIAL",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#CorporateCalendar", "#EditorialDesign", "#PrintPublication", "#Bogor", "#PortfolioWTK"],
    },
    "bri-sustainability-report-2021": {
        "brief_id": "WTK mengerjakan desain editorial dan tata letak publikasi eksekutif untuk Sustainability Report 2021 PT Bank Rakyat Indonesia (Persero) Tbk.—menghadirkan struktur baca yang teratur dan penceritaan visual ESG yang jernih.",
        "cta_kw": "COMPRO",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#SustainabilityReport", "#EditorialDesign", "#CorporatePublication", "#ESGCommunication", "#PortfolioWTK"],
    },
    "bank-indonesia-anugerah-jurnalistik": {
        "brief_id": "Untuk program Anugerah Jurnalistik Bank Indonesia, WTK merancang key visual utama serta tampilan digital signage totem dan materi komunikasi acara yang selaras dengan karakter resmi institusi.",
        "cta_kw": "EVENT",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#CorporateCommunication", "#DigitalSignage", "#KeyVisual", "#EventBranding", "#PortfolioWTK"],
    },
    "erfina-kencana-regency-exhibition-booth": {
        "brief_id": "PT Warna Timur Kreasindo merancang custom mall exhibition booth dan grafis ruang untuk Erfina Kencana Regency—memadukan area display hunian dengan zona konsultasi di tengah atrium mal.",
        "cta_kw": "BOOTH",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#ExhibitionBooth", "#PropertyBranding", "#SpatialDesign", "#BoothDesign", "#PortfolioWTK"],
    },
    "perumda-pasar-pakuan-jaya-environmental-graphics": {
        "brief_id": "WTK menata interior environmental graphics kantor pusat Perumda Pasar Pakuan Jaya Kota Bogor—meliputi grafis dinding lobi resepsionis, panel visi-misi, seri fotografi tematik berbingkai, hingga grafis dan penunjuk arah koridor.",
        "cta_kw": "SPATIAL",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#EnvironmentalGraphics", "#OfficeBranding", "#Wayfinding", "#SpatialDesign", "#PortfolioWTK"],
    },
    "royal-hotel-bogor-lounge-bar-spatial": {
        "brief_id": "Untuk area lounge Royal Hotel Bogor, PT Warna Timur Kreasindo mengembangkan konsep desain spasial hospitality, custom bar counter, serta arahan material dan pencahayaan interior yang hangat dan modern.",
        "cta_kw": "SPATIAL",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#HospitalityDesign", "#InteriorConcept", "#SpatialDesign", "#Bogor", "#PortfolioWTK"],
    },
    "omron-robotics-event-backwall": {
        "brief_id": "PT Warna Timur Kreasindo merancang identitas visual acara dan desain backwall panggung skala besar untuk seminar Industrial Robotics OMRON Indonesia—menjaga ketajaman pesan teknologi di ruang acara korporasi.",
        "cta_kw": "EVENT",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#EventBackwall", "#CorporateSeminar", "#IndustrialBranding", "#LargeFormatPrint", "#PortfolioWTK"],
    },
    "samdhana-institute-jambore-nusantara": {
        "brief_id": "WTK mengerjakan desain main stage backdrop 5×3 meter, key visual utama, standing banner, dan kelengkapan visual acara Jambore Nusantara untuk The Samdhana Institute.",
        "cta_kw": "EVENT",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#StageDesign", "#EventVisual", "#KeyVisual", "#CorporateCommunication", "#PortfolioWTK"],
    },
    "pisangnoona-fnb-branding-social-content": {
        "brief_id": "Untuk Pisangnoona Karawang, WTK merancang menu signage akrilik, flyer promosi meja A5, kartu visual foto produk, serta rangkaian konten promo Instagram Story & Feed yang seragam.",
        "cta_kw": "FNB",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#FnBBranding", "#MenuDesign", "#SocialMediaCampaign", "#UMKMNaikKelas", "#PortfolioWTK"],
    },
    "hospitality-wood-brass-sign-system": {
        "brief_id": "PT Warna Timur Kreasindo merancang sistem penunjuk arah (wayfinding sign system) lengkap dengan keluarga piktogram kustom dan spesifikasi material kayu mahoni gelap serta plat kuningan brushed untuk area resor dan perhotelan.",
        "cta_kw": "SIGNAGE",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#Wayfinding", "#SignSystem", "#HospitalityBranding", "#SpatialDesign", "#PortfolioWTK"],
    },
    "hm-sampoerna-corporate-ramadan-gathering": {
        "brief_id": "WTK menyiapkan desain backdrop panggung ballroom skala besar serta arahan visual acara Buka Puasa Bersama Media PT HM Sampoerna Tbk. di Jakarta lengkap hingga artwork siap produksi.",
        "cta_kw": "EVENT",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#BallroomStage", "#CorporateEvent", "#EventDesign", "#VisualDirection", "#PortfolioWTK"],
    },
    "pt-yasunli-palm-hill-golf-cart-branding": {
        "brief_id": "PT Warna Timur Kreasindo menangani desain stiker kaca armada 80×20 cm, penempatan media luar ruang, hingga supervisi cetak dan pemasangan untuk branding golf cart PT Yasunli Abadi Utama Plastik di Palm Hill Golf Club Sentul.",
        "cta_kw": "BRANDING",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#FleetBranding", "#OOHAdvertising", "#BrandPlacement", "#IndustrialMarketing", "#PortfolioWTK"],
    },
    "sumbawa-timur-mining-world-environment-day-2022": {
        "brief_id": "Untuk peringatan World Environment Day 2022 PT Sumbawa Timur Mining (#OnlyOneEarth), WTK merancang identitas visual ESG, plakat penghargaan akrilik melingkar, kaos kampanye, serta tumbler metalik kustom dalam tiga pilihan warna.",
        "cta_kw": "MERCH",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#ESGDesign", "#WorldEnvironmentDay", "#CorporateMerchandise", "#AwardPlaque", "#PortfolioWTK"],
    },
    "pt-sumbawa-timur-mining-corporate-identity": {
        "brief_id": "PT Warna Timur Kreasindo mengembangkan sistem identitas menyeluruh 'Copper Powers Progress' bagi PT Sumbawa Timur Mining (STM)—mencakup stationery eksekutif, sistem UI website, majalah editorial Bune Haba, visual media sosial, seragam & helm safety lapangan, hingga branding kendaraan operasional.",
        "cta_kw": "BRAND",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#BrandIdentity", "#CorporateBranding", "#MiningIndustry", "#EditorialMagazine", "#PortfolioWTK"],
    },
    "pt-sumbawa-timur-geothermal-corporate-identity": {
        "brief_id": "Untuk PT Sumbawa Timur Geothermal (STG) ('Nature Energizing Progress'), WTK menyusun sistem identitas korporasi end-to-end meliputi stationery, website & media sosial, seragam lapangan, rompi & helm HSE, livery kendaraan site, serta merchandise korporasi.",
        "cta_kw": "BRAND",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#CleanEnergyBranding", "#CorporateIdentity", "#GeothermalIndonesia", "#HSEBranding", "#PortfolioWTK"],
    },
    "vale-base-metals-exhibition-booth-2025": {
        "brief_id": "PT Warna Timur Kreasindo merancang paviliun pameran arsitektural Vale Base Metals ('Providing Mineral Security') 2025—menghadirkan dinding display mineral melengkung, taman vertikal biofilik, grafis ruang, serta lounge konsultasi VIP.",
        "cta_kw": "BOOTH",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#ExhibitionBooth", "#3DBoothDesign", "#BiophilicDesign", "#MiningExhibition", "#PortfolioWTK"],
    },
    "mining-exploration-field-photography": {
        "brief_id": "Tim produksi WTK melakukan peliputan fotografi industrial langsung di lokasi eksplorasi pertambangan—mendokumentasikan operasi helikopter, safety briefing, kru pengeboran, potret geolog, hingga gudang core logging untuk perpustakaan foto korporasi.",
        "cta_kw": "FOTO",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#IndustrialPhotography", "#MiningPhotography", "#CorporateDocumentary", "#FieldProduction", "#PortfolioWTK"],
    },
    "industrial-fabrication-engineering-photography": {
        "brief_id": "Untuk HBSM Industrial Engineering, WTK memproduksi seri fotografi workshop fabrikasi baja, pengelasan presisi, perbaikan pompa industri, potret editorial tim engineering, hingga dokumentasi kolaborasi kantor.",
        "cta_kw": "FOTO",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#IndustrialPhotography", "#Fabrication", "#EngineeringPhotography", "#CompanyProfilePhoto", "#PortfolioWTK"],
    },
    "commercial-product-studio-photography": {
        "brief_id": "PT Warna Timur Kreasindo mengarahkan pemotretan studio produk skincare dan kecantikan dengan pencahayaan presisi serta retouching akurat warna—siap untuk e-commerce, katalog ritel, dan kampanye iklan digital.",
        "cta_kw": "FOTO",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#ProductPhotography", "#SkincarePhotography", "#CommercialStudio", "#Packshot", "#PortfolioWTK"],
    },
    "koni-kota-bogor-indoor-action-film": {
        "brief_id": "PT Warna Timur Kreasindo memproduksi film aksi olahraga berdurasi 60 detik untuk KONI Kota Bogor dengan sinematografi pencahayaan dramatis, ritme penyuntingan cepat, color grading sinematik, dan desain suara perkusif.",
        "cta_kw": "VIDEO",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#VideoProduction", "#SportFilm", "#Cinematography", "#KONIKotaBogor", "#PortfolioWTK"],
    },
    "birdie-brand-commercial-film": {
        "brief_id": "WTK memproduksi film komersial resmi Birdie dengan arahan visual gaya hidup golf kontemporer, detail material produk, dan color grading editorial yang selaras dengan materi pameran serta lookbook cetak Birdie.",
        "cta_kw": "VIDEO",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#BrandFilm", "#CommercialVideo", "#VideoProduction", "#GolfLifestyle", "#PortfolioWTK"],
    },
    "elti-gramedia-english-curriculum-books": {
        "brief_id": "Untuk ELTI Gramedia, PT Warna Timur Kreasindo merancang arsitektur sampul 49 jilid buku kurikulum bahasa Inggris dari TK hingga TOEFL®, kode warna & punggung buku 7 jenjang, ilustrasi karakter kustom, tata letak isi akademik, hingga persiapan pracetak.",
        "cta_kw": "EDITORIAL",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#BookDesign", "#EditorialIllustration", "#PublishingSystem", "#ELTIGramedia", "#PortfolioWTK"],
    },
    "stm-stg-cultural-heritage-desk-calendar-2027": {
        "brief_id": "PT Warna Timur Kreasindo merancang Kalender Meja Spiral A5 (26 halaman) 2027 untuk PT Sumbawa Timur Mining & PT Sumbawa Timur Geothermal bertema 'Khazanah Bumi Nggahi Rawi Pahu'—menghadirkan 12 ilustrasi budaya Dompu bergaya cukil kayu indigo-emas, narasi dwibahasa, dan spesifikasi pracetak.",
        "cta_kw": "EDITORIAL",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#CorporateCalendar", "#CulturalIllustration", "#EditorialDesign", "#DompuHeritage", "#PortfolioWTK"],
    },
}


# ---------------------------------------------------------------------------
# Pure-Visual Image Primitives & Real Studio Surface Textures
# ---------------------------------------------------------------------------

def _img_uri(im: Image.Image, q: int = 95) -> str:
    buf = io.BytesIO()
    im.convert("RGB").save(buf, format="JPEG", quality=q, subsampling=0)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def _load_surface_textures() -> dict[str, str]:
    """Harvest clean, genuine studio tabletop textures from Website-WTK's real photos."""
    cal_dir = WEBSITE_REPO / "public/images/wtk/portfolio/stm-calendar-2027"
    mda_dir = WEBSITE_REPO / "public/images/wtk/portfolio/mda"
    out: dict[str, str] = {}

    def _tile_seamless(path: Path, box: tuple[int, int, int, int], contrast: float = 1.04) -> str:
        with Image.open(path) as raw:
            patch = raw.convert("RGB").crop(box)
        pw, ph = patch.size
        slab = Image.new("RGB", (pw * 2, ph * 2))
        slab.paste(patch, (0, 0))
        slab.paste(patch.transpose(Image.Transpose.FLIP_LEFT_RIGHT), (pw, 0))
        slab.paste(patch.transpose(Image.Transpose.FLIP_TOP_BOTTOM), (0, ph))
        slab.paste(patch.transpose(Image.Transpose.ROTATE_180), (pw, ph))
        slab = slab.resize((1080, 1350), Image.Resampling.LANCZOS)
        slab = ImageEnhance.Contrast(slab).enhance(contrast)
        return _img_uri(slab, q=92)

    # Pure uninterrupted warm travertine stone (strictly inside stone area, zero oak edge)
    out["travertine"] = _tile_seamless(cal_dir / "01-stm-cal2027-cover.jpg", (180, 690, 510, 890), contrast=1.05)
    # Pure rich warm walnut tabletop grain
    out["walnut"] = _tile_seamless(cal_dir / "03-stm-cal2027-tambora-lakey.jpg", (20, 680, 310, 880), contrast=1.05)
    # Deep architectural dark textured slate wall
    out["slate"] = _tile_seamless(mda_dir / "01-mda-wall-logo-signage.jpg", (40, 480, 460, 860), contrast=1.06)
    return out


def crop_4x5(src: Path, x_frac: float = 0.5, top_trim_frac: float = 0.0) -> Image.Image:
    """Pure 1080x1350 full-bleed real photo crop centered at x_frac (0.0=left, 0.5=center, 1.0=right)."""
    with Image.open(src) as raw:
        rgb = raw.convert("RGB")
        w, h = rgb.size
        if top_trim_frac > 0:
            y_start = int(round(h * top_trim_frac))
            rgb = rgb.crop((0, y_start, w, h))
            w, h = rgb.size
        target_r = 1080 / 1350
        if (w / h) >= target_r:
            cw = int(round(h * target_r))
            xc = int(round(w * x_frac))
            x0 = max(0, min(w - cw, xc - cw // 2))
            cropped = rgb.crop((x0, 0, x0 + cw, h))
        else:
            ch = int(round(w / target_r))
            y0 = max(0, (h - ch) // 2)
            cropped = rgb.crop((0, y0, w, y0 + ch))
        out = cropped.resize((1080, 1350), Image.Resampling.LANCZOS)
        return ImageEnhance.Sharpness(out).enhance(1.12)


def crop_1x1(src: Path, x_frac: float = 0.5) -> Image.Image:
    """Pure 1080x1080 full-bleed square real photo crop."""
    with Image.open(src) as raw:
        rgb = raw.convert("RGB")
        w, h = rgb.size
        side = min(w, h)
        xc = int(round(w * x_frac))
        x0 = max(0, min(w - side, xc - side // 2))
        y0 = max(0, (h - side) // 2)
        cropped = rgb.crop((x0, y0, x0 + side, y0 + side))
        out = cropped.resize((1080, 1080), Image.Resampling.LANCZOS)
        return ImageEnhance.Sharpness(out).enhance(1.12)


def panorama_2x_4x5(src: Path, left_x0: int | None = None, right_x1: int | None = None) -> list[Image.Image]:
    """Seamless 2-slide full-bleed 4:5 panorama (2x 1080x1350 = 1440px of 1600px width, zero seam)."""
    with Image.open(src) as raw:
        rgb = raw.convert("RGB")
        w, h = rgb.size
        panel_w = int(round(h * (1080 / 1350)))  # 720 for 900h
        total_w = panel_w * 2  # 1440
        if left_x0 is not None:
            x0 = max(0, min(w - total_w, left_x0))
        elif right_x1 is not None:
            x0 = max(0, min(w - total_w, right_x1 - total_w))
        else:
            x0 = max(0, (w - total_w) // 2)
        im_l = rgb.crop((x0, 0, x0 + panel_w, h)).resize((1080, 1350), Image.Resampling.LANCZOS)
        im_r = rgb.crop((x0 + panel_w, 0, x0 + total_w, h)).resize((1080, 1350), Image.Resampling.LANCZOS)
        return [
            ImageEnhance.Sharpness(im_l).enhance(1.10),
            ImageEnhance.Sharpness(im_r).enhance(1.10),
        ]


def studio_extend_4x5(src: Path, pad_scale: float = 1.14, crop_box: tuple[int, int, int, int] | None = None) -> Image.Image:
    """Seamlessly stage clean-background studio mockups (stationery, devices, uniforms, paper bags)
    onto a spotless, zero-smear 1080x1350 studio cyclorama matching the photo's corner studio tones."""
    with Image.open(src) as raw:
        rgb = raw.convert("RGB")
    if crop_box is not None:
        rgb = rgb.crop(crop_box)
    w, h = rgb.size
    target_w, target_h = 1080, 1350

    # Sample pure corner patches (top-left/right and bottom-left/right) to get clean studio wall & floor tones
    def _avg_patch(bx0: int, by0: int, bx1: int, by1: int) -> tuple[int, int, int]:
        p = rgb.crop((bx0, by0, bx1, by1)).resize((1, 1), Image.Resampling.BILINEAR)
        return p.getpixel((0, 0))

    tl = _avg_patch(6, 6, 28, 28)
    tr = _avg_patch(w - 28, 6, w - 6, 28)
    bl = _avg_patch(6, h - 28, 28, h - 6)
    br = _avg_patch(w - 28, h - 28, w - 6, h - 6)
    top_c = tuple((a + b) // 2 for a, b in zip(tl, tr))
    bot_c = tuple((a + b) // 2 for a, b in zip(bl, br))

    # Build smooth vertical studio cyclorama gradient (100% artifact-free, zero vertical streaks)
    grad = Image.new("RGB", (1, target_h))
    gpx = grad.load()
    for y in range(target_h):
        t = y / (target_h - 1)
        gpx[0, y] = tuple(int(round(top_c[c] * (1 - t) + bot_c[c] * t)) for c in range(3))
    canvas = grad.resize((target_w, target_h), Image.Resampling.BILINEAR)

    scaled_w = int(round(target_w * pad_scale))
    scaled_h = int(round(h * (scaled_w / w)))
    core = rgb.resize((scaled_w, scaled_h), Image.Resampling.LANCZOS)
    x_pos = (target_w - scaled_w) // 2
    y_pos = (target_h - scaled_h) // 2

    # Feather outer 24px top/bottom edges of core cleanly into the studio cyclorama
    mask = Image.new("L", (scaled_w, scaled_h), 255)
    mpx = mask.load()
    fade = min(26, scaled_h // 10)
    for y in range(fade):
        v = int(255 * (y / fade))
        for x in range(scaled_w):
            mpx[x, y] = v
            mpx[x, scaled_h - 1 - y] = v
    canvas.paste(core, (x_pos, y_pos), mask)
    return ImageEnhance.Sharpness(canvas).enhance(1.08)


def _render_html(page: Any, html_str: str, size: tuple[int, int] = (1080, 1350)) -> Image.Image:
    page.set_content(html_str, wait_until="load")
    png = page.screenshot(type="png")
    with Image.open(io.BytesIO(png)) as raw:
        return raw.convert("RGB").resize(size, Image.Resampling.LANCZOS)


def tactile_flatlay_grid(
    page: Any,
    cards: list[Image.Image],
    cols: int,
    rows: int,
    surface_uri: str,
    dark_surface: bool = False,
    card_bg: str = "#FAF9F5",
    card_pad: str = "7px",
    obj_fit: str = "contain",
    radius: str = "3px",
    outer_pad: str = "34px 28px",
    gap: str = "20px 18px",
) -> Image.Image:
    """Render extracted flat prints/plaques/cards onto a photorealistic sunlit studio flatlay surface."""
    uris = [_img_uri(c, q=95) for c in cards]
    tilts = [-0.32, 0.24, -0.18, 0.28, 0.20, -0.26, 0.22, -0.22, -0.24, 0.26, -0.16, 0.22]
    tiles_html = "".join(
        f"""<div class="card" style="transform:rotate({tilts[i % len(tilts)]}deg)">
              <div class="sheet">
                <img src="{u}"/>
                <div class="sheen"></div>
              </div>
            </div>"""
        for i, u in enumerate(uris)
    )
    edge_c1 = "#2E2E30" if dark_surface and card_bg == "#18181A" else "#E7E3D9"
    edge_c2 = "#1B1B1D" if dark_surface and card_bg == "#18181A" else "#D2CCC0"
    gobo_op = "0.24" if dark_surface else "0.30"
    html_str = f"""<!DOCTYPE html><html><head><meta charset="utf-8"/><style>
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1080px;height:1350px;overflow:hidden}}
.scene{{
  position:relative;width:1080px;height:1350px;overflow:hidden;
  background-image:url('{surface_uri}');background-size:cover;background-position:center;
}}
.vig{{
  position:absolute;inset:0;pointer-events:none;z-index:2;
  background:
    radial-gradient(ellipse 90% 85% at 30% 22%, rgba(255,248,232,{'0.08' if dark_surface else '0.20'}) 0%, transparent 58%),
    radial-gradient(ellipse 95% 95% at 78% 84%, rgba(28,20,12,{'0.42' if dark_surface else '0.22'}) 0%, transparent 68%);
}}
.grid{{
  position:relative;z-index:5;width:1080px;height:1350px;
  padding:{outer_pad};
  display:grid;
  grid-template-columns:repeat({cols},minmax(0,1fr));
  grid-template-rows:repeat({rows},minmax(0,1fr));
  gap:{gap};
}}
.card{{display:flex;align-items:center;justify-content:center;min-width:0;min-height:0;width:100%;height:100%}}
.sheet{{
  position:relative;width:100%;height:100%;min-width:0;min-height:0;
  background:{card_bg};border-radius:{radius};padding:{card_pad};
  box-shadow:
    1px 1px 0px {edge_c1},
    2px 2.5px 0px {edge_c2},
    0px 2px 5px rgba(24,18,12,0.22),
    10px 14px 24px rgba(28,18,10,0.24),
    22px 28px 44px rgba(24,16,10,0.16);
  overflow:hidden;
}}
.sheet img{{width:100%;height:100%;object-fit:{obj_fit};display:block;filter:contrast(1.03) saturate(1.04)}}
.sheen{{position:absolute;inset:0;pointer-events:none;background:linear-gradient(132deg,rgba(255,253,245,0.16) 0%,transparent 44%,rgba(30,22,14,0.07) 100%)}}
.gobo{{position:absolute;inset:0;pointer-events:none;z-index:12;mix-blend-mode:multiply;opacity:{gobo_op}}}
.sun{{position:absolute;inset:0;pointer-events:none;z-index:13;background:linear-gradient(128deg,rgba(255,244,214,0.16) 0%,rgba(255,244,214,0.04) 36%,transparent 62%);mix-blend-mode:screen}}
</style></head><body>
<div class="scene">
  <div class="vig"></div>
  <div class="grid">{tiles_html}</div>
  <svg class="gobo" viewBox="0 0 1080 1350" preserveAspectRatio="none">
    <defs>
      <filter id="b1"><feGaussianBlur stdDeviation="24"/></filter>
      <filter id="b2"><feGaussianBlur stdDeviation="14"/></filter>
    </defs>
    <polygon points="-100,900 1180,260 1180,410 -100,1050" fill="#4A3826" opacity="0.26" filter="url(#b1)"/>
    <polygon points="-100,1220 1180,690 1180,1450 -100,1450" fill="#3E2E1E" opacity="0.30" filter="url(#b1)"/>
    <ellipse cx="990" cy="100" rx="210" ry="58" transform="rotate(-28 990 100)" fill="#403020" opacity="0.28" filter="url(#b2)"/>
    <ellipse cx="70" cy="1265" rx="250" ry="66" transform="rotate(-22 70 1265)" fill="#403020" opacity="0.28" filter="url(#b2)"/>
  </svg>
  <div class="sun"></div>
</div></body></html>"""
    return _render_html(page, html_str, (1080, 1350))


def tactile_single_board_mockup(
    page: Any,
    artwork: Image.Image,
    surface_uri: str,
    dark_surface: bool = False,
    frame_bg: str = "#FAF9F5",
    outer_pad: str = "64px 44px",
    card_pad: str = "12px",
) -> Image.Image:
    """Mount a single flat artboard / decal / calendar spread onto a realistic studio presentation surface."""
    return tactile_flatlay_grid(
        page, [artwork], cols=1, rows=1, surface_uri=surface_uri,
        dark_surface=dark_surface, card_bg=frame_bg, card_pad=card_pad,
        obj_fit="contain", radius="6px", outer_pad=outer_pad, gap="0px",
    )


def _slice_grid(src: Path, x_bounds: list[tuple[int, int]], y_bounds: list[tuple[int, int]]) -> list[Image.Image]:
    with Image.open(src) as im:
        rgb = im.convert("RGB")
        return [rgb.crop((x0, y0, x1, y1)) for y0, y1 in y_bounds for x0, x1 in x_bounds]


# ---------------------------------------------------------------------------
# Bespoke Per-Project Slide Builders (ALL 28 PROJECTS — Pure Visual Full-Bleed)
# ---------------------------------------------------------------------------

def build_project_slides(slug: str, imgs: list[Path], page: Any, tex: dict[str, str]) -> tuple[str, str, list[Image.Image]]:
    """Return (format_label, dims_str, list_of_PIL_images) tailored to each of the 28 Website-WTK projects."""

    # 01. BNI Asset Management Golf Tournament 2022 (4 source imgs -> 5 pure full-bleed 4:5 slides)
    if slug == "bni-loyalty-golf-tournament":
        s_backdrop = panorama_2x_4x5(imgs[0])  # seamless curved backdrop + counter
        s_bags = studio_extend_4x5(imgs[1], pad_scale=1.08)  # spotless studio cyclorama paper bags
        s_towel = crop_4x5(imgs[2], 0.50)      # embroidered green towel macro
        # 4-panel merch suite -> realistic sunlit travertine 2x2 studio flatlay mockup
        q_cards = _slice_grid(imgs[3], [(20, 785), (815, 1580)], [(15, 435), (465, 885)])
        s_merch = tactile_flatlay_grid(page, q_cards, 2, 2, tex["travertine"], card_pad="8px", obj_fit="cover")
        return "carousel", "1080x1350", [s_backdrop[0], s_backdrop[1], s_bags, s_towel, s_merch]

    # 02. Birdie — Exhibition Booth & Commercial Product Lookbook (5 imgs -> 6 pure full-bleed 4:5 slides)
    if slug == "birdie-exhibition-booth-commercial-photography":
        s1 = crop_4x5(imgs[0], 0.52)  # booth real
        s2 = crop_4x5(imgs[1], 0.45)  # golf club activation real
        # Lookbooks (.3 blue, .4 brown, .5 black): top_trim_frac trims off edge-clipped corner logos for clean editorial portraits
        s3 = crop_4x5(imgs[2], 0.74, top_trim_frac=0.11)  # blue lookbook right editorial
        s4 = crop_4x5(imgs[3], 0.25, top_trim_frac=0.11)  # brown lookbook left editorial
        s5 = crop_4x5(imgs[4], 0.25, top_trim_frac=0.11)  # black lookbook left editorial
        s6 = crop_4x5(imgs[4], 0.74, top_trim_frac=0.11)  # black lookbook right editorial
        return "carousel", "1080x1350", [s1, s2, s3, s4, s5, s6]

    # 03. PT Masmindo Dwi Area (MDA) — Corporate Identity & Digital System (6 imgs -> 6 pure full-bleed 4:5 slides)
    if slug == "pt-masmindo-dwi-area-corporate-identity":
        s1 = crop_4x5(imgs[0], 0.50)          # brass wall logo on dark slate
        s2 = studio_extend_4x5(imgs[1], pad_scale=1.08)  # 3D booth full-bleed spotless studio
        # .3 social media 8-post grid -> sunlit dark slate 2x4 mockup cards
        soc_cards = _slice_grid(imgs[2], [(32, 395), (415, 780), (805, 1170), (1195, 1565)], [(32, 430), (470, 868)])
        s3 = tactile_flatlay_grid(page, soc_cards, 2, 4, tex["slate"], dark_surface=True, card_bg="#18181A", card_pad="5px", obj_fit="cover", outer_pad="28px 26px", gap="16px 16px")
        # .4 stationery 4-up -> warm travertine 2x2 studio flatlay
        stat_cards = _slice_grid(imgs[3], [(20, 785), (815, 1580)], [(15, 435), (465, 885)])
        s4 = tactile_flatlay_grid(page, stat_cards, 2, 2, tex["travertine"], card_pad="7px", obj_fit="cover")
        # .5 merch 4-up -> warm walnut 2x2 studio flatlay
        merch_cards = _slice_grid(imgs[4], [(20, 785), (815, 1580)], [(15, 435), (465, 885)])
        s5 = tactile_flatlay_grid(page, merch_cards, 2, 2, tex["walnut"], dark_surface=True, card_bg="#FAF9F5", card_pad="7px", obj_fit="cover")
        # .6 operational fleet 4-panel (Hilux, Land Cruiser, Bus, Helicopter) -> sunlit travertine 2x2 tactile flatlay!
        fl_cards = _slice_grid(imgs[5], [(30, 785), (815, 1570)], [(30, 435), (465, 870)])
        s6 = tactile_flatlay_grid(page, fl_cards, 2, 2, tex["travertine"], card_pad="10px", obj_fit="contain", outer_pad="38px 28px", gap="20px 18px")
        return "carousel", "1080x1350", [s1, s2, s3, s4, s5, s6]

    # 04. ONE SIX TWO — Streetwear Brand Identity & Social Campaign (5 imgs -> 5 pure full-bleed 4:5 slides)
    if slug == "one-six-two-brand-identity-apparel":
        s1 = crop_4x5(imgs[0], 0.44)  # architectural building signage
        s2 = crop_4x5(imgs[1], 0.50)  # brushed metal 3D emblem
        # .3 social grid 8-panel -> dark slate 2x4 gallery mockup
        g_cards = _slice_grid(imgs[2], [(18, 395), (410, 785), (805, 1185), (1200, 1580)], [(18, 438), (462, 882)])
        s3 = tactile_flatlay_grid(page, g_cards, 2, 4, tex["slate"], dark_surface=True, card_bg="#18181A", card_pad="5px", obj_fit="cover", outer_pad="28px 26px", gap="16px 16px")
        # .4 apparel & skate (3 tall portrait panels) -> dark slate 3-column architectural triptych!
        a_cards = _slice_grid(imgs[3], [(20, 515), (545, 1055), (1085, 1580)], [(20, 880)])
        s4 = tactile_flatlay_grid(page, a_cards, 3, 1, tex["slate"], dark_surface=True, card_bg="#18181A", card_pad="6px", obj_fit="cover", outer_pad="330px 26px", gap="16px")
        # .5 packaging (3 tall portrait panels: box, tape, hangtag) -> warm travertine 3-column tactile triptych!
        p_cards = _slice_grid(imgs[4], [(20, 515), (545, 1055), (1085, 1580)], [(20, 880)])
        s5 = tactile_flatlay_grid(page, p_cards, 3, 1, tex["travertine"], card_pad="6px", obj_fit="cover", outer_pad="330px 26px", gap="16px")
        return "carousel", "1080x1350", [s1, s2, s3, s4, s5]

    # 05. ASPGI — Event Identity, Stage Backdrop & Delegate Collateral (4 real photos -> 5 pure full-bleed 4:5 slides)
    if slug == "aspgi-golf-superintendent-seminar-identity":
        s_stage = panorama_2x_4x5(imgs[0])  # wide ballroom stage seamless 2-slide
        s3 = crop_4x5(imgs[1], 0.50)        # polo/tote/cap flatlay on wood
        s4 = crop_4x5(imgs[2], 0.55)        # plaque + books on desk
        s5 = crop_4x5(imgs[3], 0.45)        # delegates live at course
        return "carousel", "1080x1350", [s_stage[0], s_stage[1], s3, s4, s5]

    # 06. PDAM Tirta Pakuan Kota Bogor — Corporate Desk & Wall Calendars (4 imgs -> 4 pure full-bleed 4:5 slides)
    if slug == "pdam-tirta-pakuan-corporate-calendars":
        s1 = crop_4x5(imgs[0], 0.52)  # real desk calendar on oak desk
        s2 = crop_4x5(imgs[1], 0.50)  # real wall calendar on wall
        # .3 flat white-bg desk calendar 2-up -> sunlit travertine 2-column side-by-side tabletop mockup!
        d_cards = _slice_grid(imgs[2], [(130, 775), (825, 1470)], [(50, 850)])
        s3 = tactile_flatlay_grid(page, d_cards, 2, 1, tex["travertine"], card_pad="10px", obj_fit="contain", outer_pad="310px 30px", gap="24px")
        # .4 flat white-bg wall calendar 2-up -> sunlit walnut 2-column tall calendar flatlay mockup!
        w_cards = _slice_grid(imgs[3], [(220, 770), (830, 1380)], [(35, 865)])
        s4 = tactile_flatlay_grid(page, w_cards, 2, 1, tex["walnut"], dark_surface=True, card_bg="#FAF9F5", card_pad="10px", obj_fit="contain", outer_pad="240px 32px", gap="24px")
        return "carousel", "1080x1350", [s1, s2, s3, s4]

    # 07. PT Bank Rakyat Indonesia (BRI) — Sustainability Report 2021 (1 real photo -> Single Feed 4:5)
    if slug == "bri-sustainability-report-2021":
        return "feed_portrait", "1080x1350", [crop_4x5(imgs[0], 0.50)]

    # 08. Bank Indonesia — Anugerah Jurnalistik Digital Signage (1 real photo -> Single Feed 4:5)
    if slug == "bank-indonesia-anugerah-jurnalistik":
        return "feed_portrait", "1080x1350", [crop_4x5(imgs[0], 0.52)]

    # 09. Erfina Kencana Regency — Property Exhibition Booth (1 real photo -> Single Feed 1:1 Square full booth)
    if slug == "erfina-kencana-regency-exhibition-booth":
        return "feed_square", "1080x1080", [crop_1x1(imgs[0], 0.50)]

    # 10. Perumda Pasar Pakuan Jaya — Office Interior & Environmental Graphics (5 real photos -> 5 full-bleed 4:5)
    if slug == "perumda-pasar-pakuan-jaya-environmental-graphics":
        return "carousel", "1080x1350", [
            crop_4x5(imgs[0], 0.56),
            crop_4x5(imgs[1], 0.48),
            crop_4x5(imgs[2], 0.48),
            crop_4x5(imgs[3], 0.54),
            crop_4x5(imgs[4], 0.48),
        ]

    # 11. Royal Hotel Bogor — Lounge Bar Spatial & Interior Design (1 real photo -> Single Feed 4:5)
    if slug == "royal-hotel-bogor-lounge-bar-spatial":
        return "feed_portrait", "1080x1350", [crop_4x5(imgs[0], 0.48)]

    # 12. OMRON — Industrial Robotics Event Backwall (1 wide photo -> Seamless 2-Slide Panorama 4:5)
    if slug == "omron-robotics-event-backwall":
        return "carousel", "1080x1350", panorama_2x_4x5(imgs[0])

    # 13. The Samdhana Institute — Jambore Nusantara Stage & Event (1 wide stage -> Seamless 2-Slide Panorama 4:5)
    if slug == "samdhana-institute-jambore-nusantara":
        return "carousel", "1080x1350", panorama_2x_4x5(imgs[0])

    # 14. Pisangnoona — F&B Brand Visuals, Café Collateral & Social Media (3 imgs -> 3 full-bleed 4:5 slides)
    if slug == "pisangnoona-fnb-branding-social-content":
        s1 = crop_4x5(imgs[0], 0.50)  # real café acrylic wall menu
        s2 = crop_4x5(imgs[1], 0.44)  # real table menu + food
        # .3 flat 8-card food promo grid -> sunlit warm travertine café flatlay mockup (all 8 cards visible!)
        f_cards = _slice_grid(imgs[2], [(18, 395), (412, 790), (808, 1185), (1202, 1582)], [(18, 435), (462, 882)])
        s3 = tactile_flatlay_grid(page, f_cards, 2, 4, tex["travertine"], card_pad="6px", obj_fit="cover", outer_pad="28px 26px", gap="16px 16px")
        return "carousel", "1080x1350", [s1, s2, s3]

    # 15. Hospitality Wayfinding — Wood & Brushed Brass Sign System (2 imgs -> 2 pure full-bleed 4:5 slides)
    if slug == "hospitality-wood-brass-sign-system":
        s1 = crop_4x5(imgs[0], 0.52)  # real resort corridor with brass plaques
        # .2 flat 8-plaque grid -> architectural warm walnut gallery wall mockup (all 8 plaques visible!)
        pl_cards = _slice_grid(imgs[1], [(40, 385), (425, 770), (830, 1175), (1215, 1560)], [(45, 430), (470, 855)])
        s2 = tactile_flatlay_grid(page, pl_cards, 2, 4, tex["walnut"], dark_surface=True, card_bg="#3A281C", card_pad="5px", obj_fit="cover", radius="10px", outer_pad="30px 36px", gap="18px 22px")
        return "carousel", "1080x1350", [s1, s2]

    # 16. PT HM Sampoerna Tbk. — Buka Puasa Bersama Media Stage Design (1 wide ballroom -> Seamless 2-Slide Panorama 4:5)
    if slug == "hm-sampoerna-corporate-ramadan-gathering":
        return "carousel", "1080x1350", panorama_2x_4x5(imgs[0])

    # 17. PT Yasunli Abadi Utama Plastik — Golf Cart Fleet Branding (2 imgs -> 2 pure full-bleed 4:5 slides)
    if slug == "pt-yasunli-palm-hill-golf-cart-branding":
        s1 = crop_4x5(imgs[0], 0.45)  # real golf cart fleet on course
        # .2 flat horizontal vinyl decal strip cropped tightly (zero white borders) mounted on dark architectural slate!
        with Image.open(imgs[1]) as raw:
            decal = raw.convert("RGB").crop((10, 245, 1590, 645))
        s2 = tactile_single_board_mockup(page, decal, tex["slate"], dark_surface=True, frame_bg="#FAF9F5", outer_pad="505px 30px", card_pad="8px")
        return "carousel", "1080x1350", [s1, s2]

    # 18. PT Sumbawa Timur Mining — World Environment Day 2022 (2 imgs -> 3 pure full-bleed 4:5 slides)
    if slug == "sumbawa-timur-mining-world-environment-day-2022":
        # .2 real circular acrylic award plaque on white textured wall -> pure crisp full-bleed 4:5 center crop!
        s1 = crop_4x5(imgs[1], 0.50)
        # .1 is 3-panel suite (plaque, t-shirt, tumblers) -> split t-shirt & tumblers into sunlit travertine mockups!
        p_cards = _slice_grid(imgs[0], [(20, 520), (535, 1065), (1080, 1580)], [(20, 880)])
        s2 = tactile_flatlay_grid(page, [p_cards[1]], 1, 1, tex["travertine"], card_pad="12px", obj_fit="contain", outer_pad="72px 54px")
        s3 = tactile_flatlay_grid(page, [p_cards[2]], 1, 1, tex["travertine"], card_pad="12px", obj_fit="contain", outer_pad="72px 54px")
        return "carousel", "1080x1350", [s1, s2, s3]

    # 19. PT Sumbawa Timur Mining (STM) — Integrated Brand Identity System (7 imgs -> 8 pure full-bleed 4:5 slides)
    if slug == "pt-sumbawa-timur-mining-corporate-identity":
        s_hero = panorama_2x_4x5(imgs[0])     # real Hilux fleet + Communication Dept signage seamless 2-slide
        s3 = studio_extend_4x5(imgs[1], pad_scale=1.22)  # corporate stationery suite
        s4 = studio_extend_4x5(imgs[2], pad_scale=1.22)  # responsive website devices
        s5 = studio_extend_4x5(imgs[3], pad_scale=1.22)  # Bune Haba magazine open spread
        s6 = studio_extend_4x5(imgs[4], pad_scale=1.18)  # social media hand + 6 posts
        s7 = studio_extend_4x5(imgs[5], pad_scale=1.22)  # field uniform & boots
        # .7 fleet & merch 4-up -> crisp sunlit travertine 2x2 mockup
        fm_cards = _slice_grid(imgs[6], [(20, 785), (815, 1580)], [(15, 435), (465, 885)])
        s8 = tactile_flatlay_grid(page, fm_cards, 2, 2, tex["travertine"], card_pad="7px", obj_fit="cover")
        return "carousel", "1080x1350", [s_hero[0], s_hero[1], s3, s4, s5, s6, s7, s8]

    # 20. PT Sumbawa Timur Geothermal (STG) — Clean Energy Brand Identity (7 imgs -> 8 pure full-bleed 4:5 slides)
    if slug == "pt-sumbawa-timur-geothermal-corporate-identity":
        s_hero = panorama_2x_4x5(imgs[0])     # real STG Hilux + mountain backdrop seamless 2-slide
        s3 = studio_extend_4x5(imgs[1], pad_scale=1.22)  # stationery suite
        s4 = studio_extend_4x5(imgs[2], pad_scale=1.22)  # website devices
        s5 = studio_extend_4x5(imgs[3], pad_scale=1.18)  # social media suite
        s6 = studio_extend_4x5(imgs[4], pad_scale=1.22)  # field uniform
        s7 = studio_extend_4x5(imgs[5], pad_scale=1.22)  # HSE helmets & vest
        fm_cards = _slice_grid(imgs[6], [(20, 785), (815, 1580)], [(15, 435), (465, 885)])
        s8 = tactile_flatlay_grid(page, fm_cards, 2, 2, tex["travertine"], card_pad="7px", obj_fit="cover")
        return "carousel", "1080x1350", [s_hero[0], s_hero[1], s3, s4, s5, s6, s7, s8]

    # 21. Vale Base Metals — Exhibition Booth & Spatial Design 2025 (4 imgs -> 5 pure full-bleed 4:5 slides)
    if slug == "vale-base-metals-exhibition-booth-2025":
        s_front = panorama_2x_4x5(imgs[0])    # iconic front booth seamless 2-slide (Vale Base Metals + VALE arch!)
        s3 = crop_4x5(imgs[1], 0.56)          # real side-angle booth
        # .3 & .4 are 3D white-background architectural booth renders -> sleek architectural studio plates (zero cyan edge smear!)
        with Image.open(imgs[2]) as r3:
            b3 = r3.convert("RGB")
        with Image.open(imgs[3]) as r4:
            b4 = r4.convert("RGB")
        s4 = tactile_single_board_mockup(page, b3, tex["slate"], dark_surface=True, frame_bg="#FFFFFF", outer_pad="355px 28px", card_pad="10px")
        s5 = tactile_single_board_mockup(page, b4, tex["travertine"], dark_surface=False, frame_bg="#FFFFFF", outer_pad="355px 28px", card_pad="10px")
        return "carousel", "1080x1350", [s_front[0], s_front[1], s3, s4, s5]

    # 22. Mining Exploration & Field Operations Photography (8 real field photos -> 8 pure full-bleed 4:5 slides)
    if slug == "mining-exploration-field-photography":
        xf = [0.50, 0.54, 0.54, 0.44, 0.50, 0.46, 0.52, 0.55]
        return "carousel", "1080x1350", [crop_4x5(im, xf[i % len(xf)]) for i, im in enumerate(imgs)]

    # 23. Industrial Fabrication, Machinery & Corporate Photography (5 real photos -> 5 pure full-bleed 4:5 slides)
    if slug == "industrial-fabrication-engineering-photography":
        xf = [0.46, 0.50, 0.50, 0.50, 0.52]
        return "carousel", "1080x1350", [crop_4x5(im, xf[i % len(xf)]) for i, im in enumerate(imgs)]

    # 24. Commercial Skincare & Beauty Product Photography (4 real studio photos -> 4 pure full-bleed 4:5 slides)
    if slug == "commercial-product-studio-photography":
        return "carousel", "1080x1350", [crop_4x5(im, 0.50) for im in imgs]

    # 25. KONI Kota Bogor — Indoor Action Sport Film (1 cinema still -> Single Feed 1:1 Square pure visual)
    if slug == "koni-kota-bogor-indoor-action-film":
        return "feed_square", "1080x1080", [crop_1x1(imgs[0], 0.50)]

    # 26. Birdie — Brand Commercial & Product Film (1 cinema still -> Single Feed 1:1 Square clean hero portrait)
    if slug == "birdie-brand-commercial-film":
        return "feed_square", "1080x1080", [crop_1x1(imgs[0], 0.72)]

    # 27. ELTI Gramedia — 49-Volume English Curriculum Publishing System (6 imgs -> 6 pure full-bleed 4:5 slides)
    if slug == "elti-gramedia-english-curriculum-books":
        s1 = crop_4x5(imgs[0], 0.50)  # real 6-book sunlit overhead collection
        s2 = crop_4x5(imgs[1], 0.48)  # real TOEFL flagship on walnut desk
        s3 = crop_4x5(imgs[2], 0.50)  # real Early Learners books
        s4 = crop_4x5(imgs[3], 0.50)  # real Secondary Teens books
        s5 = crop_4x5(imgs[4], 0.48)  # real Adult EAC books
        # .6 flat curriculum system board -> slice the 6 colorful curriculum cover tiers into a warm walnut 2x3 flatlay mockup!
        elti_cards = _slice_grid(
            imgs[5],
            [(50, 295), (305, 550), (560, 800), (810, 1050), (1060, 1300), (1310, 1550)],
            [(145, 515)],
        )
        s6 = tactile_flatlay_grid(page, elti_cards, 2, 3, tex["walnut"], dark_surface=True, card_bg="#FAF9F5", card_pad="8px", obj_fit="contain", outer_pad="34px 36px", gap="22px 24px")
        return "carousel", "1080x1350", [s1, s2, s3, s4, s5, s6]

    # 28. PT Sumbawa Timur Mining & Geothermal — 2027 Cultural Heritage Desk Calendar (4 imgs -> 6 pure full-bleed 4:5)
    if slug == "stm-stg-cultural-heritage-desk-calendar-2027":
        s1 = crop_4x5(imgs[0], 825 / 1600)
        s2 = crop_4x5(imgs[1], 465 / 1600)
        s3 = crop_4x5(imgs[1], 1150 / 1600)
        s4 = crop_4x5(imgs[2], 455 / 1600)
        s5 = crop_4x5(imgs[2], 1175 / 1600)
        # Slide 06: Photorealistic sunlit travertine stone studio flatlay mockup of all 12 calendar cards!
        cal_cards = _slice_grid(
            imgs[3],
            [(332, 513), (540, 721), (750, 931), (960, 1141), (1168, 1349), (1378, 1559)],
            [(173, 430), (527, 784)],
        )
        s6 = tactile_flatlay_grid(page, cal_cards, 4, 3, tex["travertine"], card_pad="7px", obj_fit="contain", outer_pad="34px 26px", gap="20px 16px")
        return "carousel", "1080x1350", [s1, s2, s3, s4, s5, s6]

    # Fallback for any future website project added later
    if len(imgs) == 1:
        return "feed_portrait", "1080x1350", [crop_4x5(imgs[0], 0.50)]
    return "carousel", "1080x1350", [crop_4x5(im, 0.50) for im in imgs[:8]]


def _build_caption_txt(
    proj: dict[str, Any],
    idx: int,
    fmt: str,
    dims: str,
    slide_urls: list[str],
    copy_meta: dict[str, Any],
) -> tuple[str, str, str]:
    slug = proj["slug"]
    title = proj["title"]
    client = proj["clientName"]
    cat = proj["category"]
    year = str(proj.get("year", "WTK Archive"))
    deliv_lines = "\n".join(f"• {d}" for d in proj.get("deliverables", []))
    website_url = f"{WEBSITE_BASE_URL}/{slug}"
    video_urls = proj.get("videoUrls") or []
    video_line_id = f"\nTonton film lengkapnya: {video_urls[0]}" if video_urls else ""
    video_line_en = f"\nWatch the full film: {video_urls[0]}" if video_urls else ""
    swipe_note = "\n\nGeser untuk melihat rangkaian visual pengerjaannya secara utuh." if len(slide_urls) > 1 else ""

    caption_id = (
        f"{title}\n"
        f"Klien: {client} · {cat} ({year})\n\n"
        f"{copy_meta['brief_id']}{swipe_note}\n\n"
        f"Ruang lingkup pengerjaan:\n{deliv_lines}\n\n"
        f"Lihat studi kasus & galeri lengkapnya di website resmi WTK:\n{website_url}{video_line_id}\n\n"
        f"Ingin mendiskusikan proyek {cat.lower()} untuk perusahaan atau brand Anda? "
        f"Kirim DM \"{copy_meta['cta_kw']}\" ke @warnatimurkreasindo."
    )
    caption_en = (
        f"{title} ({client}, {year}) — {proj['summary']} "
        f"Full case study on our website: {website_url}{video_line_en} "
        f"DM \"{copy_meta['cta_kw']}\" to @warnatimurkreasindo."
    )
    hashtags = " ".join(copy_meta["tags"])
    urls_block = (
        "\n".join(f"Slide {i:02d}: {u}" for i, u in enumerate(slide_urls, 1))
        if len(slide_urls) > 1
        else f"Feed Image: {slide_urls[0]}"
    )
    ready_txt = (
        f"====================================================================\n"
        f"PT WARNA TIMUR KREASINDO (@warnatimurkreasindo)\n"
        f"WEBSITE WTK 1 PORTFOLIO SOCIAL PACK (PURE VISUAL) — PROYEK #{idx:02d} / 28\n"
        f"====================================================================\n"
        f"Judul Proyek : {title}\n"
        f"Klien        : {client}\n"
        f"Kategori     : {cat} ({year})\n"
        f"Format IG    : {fmt.upper()} ({len(slide_urls)} slide · {dims} sRGB JPEG · Pure Visual Full-Bleed)\n"
        f"Website WTK  : {website_url}\n"
        f"Status       : review (AUTO_PUBLISH=false · Manual Posting)\n\n"
        f"LINK DOWNLOAD HP (RAW GITHUB HTTPS):\n{urls_block}\n\n"
        f"--------------------------------------------------------------------\n"
        f"CAPTION INDONESIA (SIAP COPY-PASTE — SEMUA TEKS DI CAPTION)\n"
        f"--------------------------------------------------------------------\n"
        f"{caption_id}\n\n"
        f"{hashtags}\n\n"
        f"--------------------------------------------------------------------\n"
        f"ENGLISH COPY (OPSIONAL)\n"
        f"--------------------------------------------------------------------\n"
        f"{caption_en}\n"
    )
    return caption_id, caption_en, ready_txt


def main() -> int:
    cms = json.loads((WEBSITE_REPO / "data/cms-content.json").read_text(encoding="utf-8"))
    projects = sorted(
        [p for p in cms["projects"] if p.get("status", "published") == "published"],
        key=lambda x: int(x.get("sortOrder") or x.get("indexCode") or 0),
    )

    content_root = PORTFOLIO_REPO / "content"
    if content_root.exists():
        shutil.rmtree(content_root)
    content_root.mkdir(parents=True, exist_ok=True)
    catalog_path = PORTFOLIO_REPO / "catalog/wtk_portfolio_social_catalog.json"
    catalog_path.parent.mkdir(parents=True, exist_ok=True)

    tex = _load_surface_textures()
    chrome_path = shutil.which("google-chrome") or "/usr/bin/google-chrome"
    catalog_items: list[dict[str, Any]] = []
    total_images = 0

    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=chrome_path,
            headless=True,
            args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"],
        )
        page = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)

        for idx, proj in enumerate(projects, 1):
            slug = proj["slug"]
            folder_name = f"{idx:02d}_{slug}"
            proj_dir = content_root / folder_name
            proj_dir.mkdir(parents=True, exist_ok=True)

            # Gather unique existing source images (cover first, then gallery)
            raw_srcs: list[str] = []
            if proj.get("coverImageUrl"):
                raw_srcs.append(proj["coverImageUrl"])
            for g in proj.get("gallery", []):
                s = g.get("src") if isinstance(g, dict) else g
                if s and s not in raw_srcs:
                    raw_srcs.append(s)
            imgs = [WEBSITE_REPO / "public" / s.lstrip("/") for s in raw_srcs if (WEBSITE_REPO / "public" / s.lstrip("/")).is_file()]

            fmt, dims, rendered = build_project_slides(slug, imgs, page, tex)
            slide_files: list[str] = []
            for s_i, pil_im in enumerate(rendered, 1):
                if len(rendered) == 1:
                    suffix = "feed_1x1" if dims == "1080x1080" else "feed_4x5"
                    fname = f"wtk_{idx:02d}_{slug}_{suffix}.jpg"
                else:
                    fname = f"wtk_{idx:02d}_{slug}_slide_{s_i:02d}.jpg"
                pil_im.convert("RGB").save(proj_dir / fname, format="JPEG", quality=94, subsampling=0, optimize=True)
                slide_files.append(fname)

            total_images += len(slide_files)
            slide_urls = [f"{RAW_BASE_URL}/content/{folder_name}/{fn}" for fn in slide_files]
            copy_meta = ID_COPY.get(
                slug,
                {
                    "brief_id": proj.get("overview") or proj["summary"],
                    "cta_kw": "WTK",
                    "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#PortfolioWTK"],
                },
            )
            cap_id, cap_en, ready_txt = _build_caption_txt(proj, idx, fmt, dims, slide_urls, copy_meta)
            (proj_dir / "READY_TO_COPY.txt").write_text(ready_txt, encoding="utf-8")

            meta = {
                "index": idx,
                "slug": slug,
                "folder": f"content/{folder_name}",
                "title": proj["title"],
                "client": proj["clientName"],
                "sector": proj.get("sector", ""),
                "category": proj["category"],
                "year": str(proj.get("year", "WTK Archive")),
                "style": "pure_visual_full_bleed",
                "format": fmt,
                "dimensions": dims,
                "slide_count": len(slide_files),
                "source_image_count": len(imgs),
                "files": slide_files,
                "public_urls": slide_urls,
                "website_url": f"{WEBSITE_BASE_URL}/{slug}",
                "deliverables": proj.get("deliverables", []),
                "caption_id": cap_id,
                "caption_en": cap_en,
                "hashtags": copy_meta["tags"],
                "status": "review",
                "auto_publish": False,
                "generated_at": datetime.now(timezone.utc).isoformat(),
            }
            (proj_dir / "metadata.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            catalog_items.append(meta)
            print(f"[{idx:02d}/{len(projects):02d}] {slug} -> {fmt} ({len(slide_files)}x {dims})")

        browser.close()

    catalog = {
        "schema_version": 2,
        "style": "pure_visual_full_bleed_with_tactile_mockups",
        "source_website_repo": "HendroHermawan/Website-WTK",
        "portfolio_social_repo": "HendroHermawan/wtk-social-portfolio",
        "brand": "PT Warna Timur Kreasindo (@warnatimurkreasindo)",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "auto_publish": False,
        "total_projects": len(catalog_items),
        "total_rendered_images": total_images,
        "format_summary": {
            "carousel_4x5": sum(1 for x in catalog_items if x["format"] == "carousel"),
            "feed_portrait_4x5": sum(1 for x in catalog_items if x["format"] == "feed_portrait"),
            "feed_square_1x1": sum(1 for x in catalog_items if x["format"] == "feed_square"),
        },
        "projects": catalog_items,
    }
    catalog_path.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    rows_md = []
    for item in catalog_items:
        fmt_label = (
            f"Carousel ({item['slide_count']} slide · `1080×1350`)"
            if item["format"] == "carousel"
            else (
                "Single Feed (`1080×1080`)"
                if item["format"] == "feed_square"
                else "Single Feed (`1080×1350`)"
            )
        )
        cover_u = item["public_urls"][0]
        rows_md.append(
            f"| {item['index']:02d} | **{item['client']}** — {item['title']} | {item['category']} | {fmt_label} | [Cover]({cover_u}) · [Folder]({item['folder']}/) · [Caption]({item['folder']}/READY_TO_COPY.txt) |"
        )
    readme = (
        "# PT Warna Timur Kreasindo — Pure Visual Full-Bleed Portfolio Studio (v2)\n\n"
        "Repositori konten Instagram **1-to-1** dari **[HendroHermawan/Website-WTK](https://github.com/HendroHermawan/Website-WTK)** (`1 Proyek = 1 Konten`) "
        "dengan standar **Pure Visual Full-Bleed** untuk **`@warnatimurkreasindo`**:\n"
        "- **100% Visual Murni Full-Bleed (`1080×1350` 4:5 & `1080×1080` 1:1):** Tanpa teks overlay, tanpa pill, tanpa tombol CTA, tanpa bingkai kotak.\n"
        "- **Tactile Studio Mockups:** Seluruh materi flat/non-mockup (kalender, kartu promo, papan signage, decal, kolase identitas) dipentaskan ke dalam mockup meja batu travertine, kayu walnut, dan slate arsitektural dengan cahaya jendela & bayangan realistis.\n"
        "- **Seamless 2-Slide Panoramas:** Booth pameran & panggung lebar `16:9` disajikan menyambung penuh lintas 2 slide tanpa memotong sisi penting.\n"
        "- **Semua Teks di Caption:** Deskripsi pekerjaan, daftar *deliverables*, link studi kasus Website WTK, dan CTA DM tersedia lengkap di `READY_TO_COPY.txt`.\n\n"
        "## Ringkasan Produksi (100% Gratis · Rp 0 · `AUTO_PUBLISH=false`)\n"
        f"- **Total Proyek:** `{len(catalog_items)} proyek`\n"
        f"- **Total Aset Visual:** `{total_images} gambar sRGB JPEG`\n"
        f"- **Carousel (`1080×1350`):** `{catalog['format_summary']['carousel_4x5']} proyek`\n"
        f"- **Single Feed Portrait (`1080×1350`):** `{catalog['format_summary']['feed_portrait_4x5']} proyek`\n"
        f"- **Single Feed Square (`1080×1080`):** `{catalog['format_summary']['feed_square_1x1']} proyek`\n\n"
        "## Daftar Lengkap 28 Konten Portofolio\n\n"
        "| # | Proyek & Klien | Kategori | Format & Ukuran | Akses Cepat |\n"
        "| --- | --- | --- | --- | --- |\n"
        + "\n".join(rows_md)
        + "\n"
    )
    (PORTFOLIO_REPO / "README.md").write_text(readme, encoding="utf-8")
    print(f"\nALL DONE (v2 Pure Visual): {len(catalog_items)} projects, {total_images} sRGB JPEG images!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
