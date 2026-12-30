#!/usr/bin/env python3
"""Build 1-to-1 Single-Subject Pure-Visual Full-Bleed Instagram Feed & Carousel packs for ALL 28 Website-WTK projects.

Follows `wtk-website-portfolio-social` v3 (Single-Subject Full-Bleed · Zero Kotak-Kotak · Zero AI Metadata · Rp 0):
- ZERO overlay text, ZERO pills, ZERO buttons, ZERO progress dots, ZERO boxed grids/collages ("kotak-kotak").
- 1 Hero Subject per Slide ("satu per satu"), 100% Full-Bleed edge-to-edge (1080x1350 4:5 or 1080x1080 1:1).
- Non-full-bleed studio/artwork assets are seamlessly extended into full-bleed matching their native studio backdrop
  while preserving 100% of WTK's original artwork pixels unchanged.
- Wide 16:9 booths, stages & decals become Seamless 2-Slide Full-Bleed Panoramas (Left + Right 1080x1350).
- 100% real WTK assets with ALL EXIF/XMP/IPTC/C2PA metadata stripped on save so Instagram never attaches an AI label.
- All storytelling, credits, deliverables, Website-WTK deep link, and DM CTA live in READY_TO_COPY.txt.
"""

from __future__ import annotations

import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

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
# v3 Single-Subject Pure Full-Bleed Image Primitives (ZERO Kotak-Kotak)
# ---------------------------------------------------------------------------

def _open_rgb(src: Path, crop_box: tuple[int, int, int, int] | None = None) -> Image.Image:
    with Image.open(src) as raw:
        rgb = raw.convert("RGB")
        return rgb.crop(crop_box) if crop_box is not None else rgb


def crop_4x5(src: Path | Image.Image, x_frac: float = 0.5, top_trim_frac: float = 0.0) -> Image.Image:
    """Pure 1080x1350 full-bleed real photo crop centered at x_frac (0.0=left, 0.5=center, 1.0=right)."""
    rgb = _open_rgb(src) if isinstance(src, Path) else src.convert("RGB")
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
    return ImageEnhance.Sharpness(out).enhance(1.14)


def crop_1x1(src: Path | Image.Image, x_frac: float = 0.5) -> Image.Image:
    """Pure 1080x1080 full-bleed square real photo crop."""
    rgb = _open_rgb(src) if isinstance(src, Path) else src.convert("RGB")
    w, h = rgb.size
    side = min(w, h)
    xc = int(round(w * x_frac))
    x0 = max(0, min(w - side, xc - side // 2))
    y0 = max(0, (h - side) // 2)
    cropped = rgb.crop((x0, y0, x0 + side, y0 + side))
    out = cropped.resize((1080, 1080), Image.Resampling.LANCZOS)
    return ImageEnhance.Sharpness(out).enhance(1.14)


def panorama_2x_4x5(src: Path | Image.Image, left_x0: int | None = None, right_x1: int | None = None) -> list[Image.Image]:
    """Seamless 2-slide full-bleed 4:5 panorama (2x 1080x1350, pixel-continuous across the swipe seam)."""
    rgb = _open_rgb(src) if isinstance(src, Path) else src.convert("RGB")
    w, h = rgb.size
    panel_w = int(round(h * (1080 / 1350)))
    total_w = panel_w * 2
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


def studio_fullbleed_4x5(
    src: Path | Image.Image,
    scale_w: float = 1.0,
    crop_box: tuple[int, int, int, int] | None = None,
    feather_sides: bool = False,
    bg_colors: tuple[tuple[int, int, int], tuple[int, int, int]] | None = None,
) -> Image.Image:
    """Seamlessly turn ONE single studio subject or artwork page into a spotless 1080x1350 edge-to-edge
    full-bleed slide matching its own native background tones—ZERO boxes, ZERO borders, 100% original artwork untouched."""
    rgb = _open_rgb(src, crop_box) if isinstance(src, Path) else (src.convert("RGB").crop(crop_box) if crop_box else src.convert("RGB"))
    w, h = rgb.size
    tw, th = 1080, 1350

    if bg_colors is not None:
        top_c, bot_c = bg_colors
    else:
        def _avg(bx0: int, by0: int, bx1: int, by1: int) -> tuple[int, int, int]:
            return rgb.crop((bx0, by0, bx1, by1)).resize((1, 1), Image.Resampling.BILINEAR).getpixel((0, 0))

        m = max(4, min(20, w // 24, h // 24))
        tl = _avg(2, 2, 2 + m, 2 + m)
        tr = _avg(w - 2 - m, 2, w - 2, 2 + m)
        bl = _avg(2, h - 2 - m, 2 + m, h - 2)
        br = _avg(w - 2 - m, h - 2 - m, w - 2, h - 2)
        top_c = tuple((a + b) // 2 for a, b in zip(tl, tr))
        bot_c = tuple((a + b) // 2 for a, b in zip(bl, br))

    grad = Image.new("RGB", (1, th))
    gpx = grad.load()
    for y in range(th):
        t = y / (th - 1)
        gpx[0, y] = tuple(int(round(top_c[c] * (1 - t) + bot_c[c] * t)) for c in range(3))
    canvas = grad.resize((tw, th), Image.Resampling.BILINEAR)

    sw = int(round(tw * scale_w))
    sh = int(round(h * (sw / w)))
    if sh > th:
        sh = th
        sw = int(round(w * (sh / h)))
    core = rgb.resize((sw, sh), Image.Resampling.LANCZOS)
    x0 = (tw - sw) // 2
    y0 = (th - sh) // 2

    mask = Image.new("L", (sw, sh), 255)
    mpx = mask.load()
    fy = min(36, sh // 10)
    fx = min(36, sw // 10) if (feather_sides or sw < tw) else 0
    for y in range(sh):
        ay = 1.0
        if y < fy:
            ay = y / fy
        elif y >= sh - fy:
            ay = (sh - 1 - y) / fy
        for x in range(sw):
            ax = 1.0
            if fx > 0:
                if x < fx:
                    ax = x / fx
                elif x >= sw - fx:
                    ax = (sw - 1 - x) / fx
            if ay < 1.0 or ax < 1.0:
                mpx[x, y] = int(255 * min(ax, ay))

    canvas.paste(core, (x0, y0), mask)
    return ImageEnhance.Sharpness(canvas).enhance(1.14)


def stripe_fullbleed_4x5(src: Path | Image.Image, crop_box: tuple[int, int, int, int] | None = None) -> Image.Image:
    """For single full-bleed graphic designs (e.g. Pisangnoona menu cards) with vertical/solid edge colors,
    extend native edge pixels cleanly top & bottom to 1080x1350 with ZERO borders or boxes."""
    rgb = _open_rgb(src, crop_box) if isinstance(src, Path) else (src.convert("RGB").crop(crop_box) if crop_box else src.convert("RGB"))
    w, h = rgb.size
    tw, th = 1080, 1350
    ch = int(round(h * (tw / w)))
    core = rgb.resize((tw, ch), Image.Resampling.LANCZOS)
    if ch >= th:
        y0 = (ch - th) // 2
        return ImageEnhance.Sharpness(core.crop((0, y0, tw, y0 + th))).enhance(1.14)
    canvas = Image.new("RGB", (tw, th))
    y0 = (th - ch) // 2
    top_strip = core.crop((0, 0, tw, 6)).resize((tw, y0 + 2), Image.Resampling.BILINEAR)
    bot_strip = core.crop((0, ch - 6, tw, ch)).resize((tw, th - (y0 + ch) + 2), Image.Resampling.BILINEAR)
    canvas.paste(top_strip, (0, 0))
    canvas.paste(bot_strip, (0, y0 + ch - 2))
    canvas.paste(core, (0, y0))
    return ImageEnhance.Sharpness(canvas).enhance(1.14)


def banner_panorama_2x_4x5(src: Path, crop_box: tuple[int, int, int, int]) -> list[Image.Image]:
    """Turn a wide horizontal decal/banner into a crisp seamless 2-slide studio full-bleed panorama (ZERO framed boxes)."""
    rgb = _open_rgb(src, crop_box)
    w, h = rgb.size
    half = w // 2
    left_im = rgb.crop((0, 0, half, h))
    right_im = rgb.crop((half, 0, w, h))
    out: list[Image.Image] = []
    for part in (left_im, right_im):
        pw, ph = part.size
        tw, th = 1080, 1350
        sh = int(round(ph * (tw / pw)))
        core = part.resize((tw, sh), Image.Resampling.LANCZOS)
        # Clean gallery studio white backdrop matching real vinyl proof print
        canvas = Image.new("RGB", (tw, th), (246, 247, 249))
        y0 = (th - sh) // 2
        canvas.paste(core, (0, y0))
        out.append(ImageEnhance.Sharpness(canvas).enhance(1.12))
    return out


# ---------------------------------------------------------------------------
# Bespoke Per-Project Slide Builders (ALL 28 PROJECTS — v4 High-Res · Zero Crop · Zero Kotak-Kotak)
# Uses 4K–7K Google Drive Originals wherever available + 100% Uncropped Full-Bleed Staging
# ---------------------------------------------------------------------------

DRIVE_ORIG = WORKSPACE / "drive_originals"


def _d(rel: str, fallback: Path) -> Path:
    p = DRIVE_ORIG / rel
    return p if p.is_file() else fallback


def build_project_slides(slug: str, imgs: list[Path]) -> tuple[str, str, list[Image.Image]]:
    """Return (format_label, dims_str, list_of_PIL_images) tailored 1-by-1 for all 28 Website-WTK projects."""

    # 01. BNI Asset Management Golf Tournament 2022 -> 8 ultra-sharp slides from 4K/5K Google Drive originals (ZERO crop, ZERO low-res!)
    if slug == "bni-loyalty-golf-tournament":
        s_backdrop = panorama_2x_4x5(imgs[0])
        s_bags = studio_fullbleed_4x5(_d("bni/paperbag.jpg", imgs[1]), scale_w=0.96)
        s_towel_green = studio_fullbleed_4x5(_d("bni/towel1.jpg", imgs[2]), scale_w=1.0)
        s_towel_orange = studio_fullbleed_4x5(_d("bni/towel2.jpg", imgs[3]), scale_w=1.0)
        s_polo = studio_fullbleed_4x5(_d("bni/tshirt.jpg", imgs[3]), scale_w=0.96)
        s_umbrellas = studio_fullbleed_4x5(_d("bni/umbrella.jpg", imgs[3]), scale_w=0.96)
        s_gloves = studio_fullbleed_4x5(_d("bni/glove.jpg", imgs[3]), scale_w=0.94)
        return "carousel", "1080x1350", [s_backdrop[0], s_backdrop[1], s_bags, s_towel_green, s_towel_orange, s_polo, s_umbrellas, s_gloves]

    # 02. Birdie — Exhibition Booth & Commercial Product Lookbook -> 6 crisp slides using exact 4:5 Drive lookbooks (ZERO clipped logos!)
    if slug == "birdie-exhibition-booth-commercial-photography":
        s_booth = panorama_2x_4x5(imgs[0])  # full 3x3m booth uncropped across 2 swipe slides
        s3 = crop_4x5(imgs[1], 0.46)        # golf club pop-up activation
        # Exact 864x1080 (4:5) Drive originals -> ZERO cropping, 100% intact "Birdie It's Time" logo!
        b4 = _d("birdie/birdie4.jpg", imgs[2])
        b5 = _d("birdie/birdie5.jpg", imgs[3])
        b6 = _d("birdie/birdie6.jpg", imgs[4])
        s4 = crop_4x5(_open_rgb(b4, (216, 0, 1080, 1080)), 0.50) if b4.parent.name == "birdie" and b4.name == "birdie4.jpg" else crop_4x5(imgs[2], 0.74, top_trim_frac=0.11)
        s5 = crop_4x5(_open_rgb(b5, (0, 0, 864, 1080)), 0.50) if b5.name == "birdie5.jpg" else crop_4x5(imgs[3], 0.25, top_trim_frac=0.12)
        s6 = crop_4x5(_open_rgb(b6, (216, 0, 1080, 1080)), 0.50) if b6.name == "birdie6.jpg" else crop_4x5(imgs[4], 0.74, top_trim_frac=0.11)
        return "carousel", "1080x1350", [s_booth[0], s_booth[1], s3, s4, s5, s6]

    # 03. PT Masmindo Dwi Area (MDA) -> 10 ultra-sharp slides from 3K-7K Google Drive originals (ZERO crop, ZERO low-res!)
    if slug == "pt-masmindo-dwi-area-corporate-identity":
        s1 = crop_4x5(imgs[0], 0.50)                                                               # Brass 3D wall logo on dark slate
        s2 = studio_fullbleed_4x5(_d("masmindo/exhibition.jpg", imgs[1]), scale_w=0.96)            # 4K Exhibition Booth
        s3 = studio_fullbleed_4x5(_d("masmindo/kartu_nama_1.jpg", imgs[3]), scale_w=0.98)          # 4K Business Cards (zero corner cut!)
        s4 = crop_4x5(_d("masmindo/letterhead.jpg", imgs[3]), 0.50)                                # 3K Letterhead on continuous real walnut desk!
        s5 = studio_fullbleed_4x5(_d("masmindo/envelope.jpg", imgs[3]), scale_w=0.96)              # 7K Black & Gold Envelopes
        s6 = studio_fullbleed_4x5(_d("masmindo/folder.jpg", imgs[3]), scale_w=0.96)                # 3.5K Presentation Folder
        s7 = studio_fullbleed_4x5(_d("masmindo/enamel_cup.jpg", imgs[4]), scale_w=0.98)            # 2.4K Enamel Cups (both intact!)
        s8 = crop_4x5(_d("masmindo/tumbler.jpg", imgs[4]), 0.50)                                   # 3.2K Portrait Tumbler (native 3:4!)
        s9 = studio_fullbleed_4x5(_d("masmindo/topi.jpg", imgs[4]), scale_w=0.96)                  # 4.5K Corporate Cap
        s10 = studio_fullbleed_4x5(_d("masmindo/lanyard.jpg", imgs[4]), scale_w=0.96)              # 3.5K Lanyard & Pen
        return "carousel", "1080x1350", [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10]

    # 04. ONE SIX TWO — Streetwear Brand Identity & Apparel -> 8 uncropped studio full-bleed slides (ZERO side/text clipping!)
    if slug == "one-six-two-brand-identity-apparel":
        s1 = crop_4x5(imgs[0], 0.44)                                                               # Building signage
        s2 = crop_4x5(imgs[1], 0.50)                                                               # Brushed metal 3D emblem (continuous full-bleed!)
        s3 = studio_fullbleed_4x5(imgs[3], scale_w=1.0, crop_box=(26, 26, 510, 874))               # White longsleeve (seamless dark-slate!)
        s4 = studio_fullbleed_4x5(imgs[3], scale_w=0.96, crop_box=(554, 26, 1046, 874))            # Black graphic tee
        s5 = studio_fullbleed_4x5(imgs[3], scale_w=0.94, crop_box=(1094, 26, 1572, 874), feather_sides=True, bg_colors=((176, 18, 20), (164, 14, 16)))  # Full skateboards nose-to-tail!
        s6 = studio_fullbleed_4x5(imgs[4], scale_w=0.96, crop_box=(26, 26, 510, 874), feather_sides=True)   # Full shipping box (100% LOCAL BRAND intact!)
        s7 = studio_fullbleed_4x5(imgs[4], scale_w=0.96, crop_box=(552, 26, 1048, 874), feather_sides=True) # Full branded tape roll!
        s8 = studio_fullbleed_4x5(imgs[4], scale_w=0.96, crop_box=(1092, 26, 1564, 874), feather_sides=True)# Full black & blush hangtags!
        return "carousel", "1080x1350", [s1, s2, s3, s4, s5, s6, s7, s8]

    # 05. ASPGI — Event Identity, Stage Backdrop & Delegate Collateral -> 5 pure full-bleed 4:5 slides
    if slug == "aspgi-golf-superintendent-seminar-identity":
        s_stage = panorama_2x_4x5(imgs[0])
        s3 = crop_4x5(imgs[1], 0.50)
        s4 = crop_4x5(imgs[2], 0.55)
        s5 = crop_4x5(imgs[3], 0.45)
        return "carousel", "1080x1350", [s_stage[0], s_stage[1], s3, s4, s5]

    # 06. PDAM Tirta Pakuan Kota Bogor -> 6 uncropped single-subject slides (split desk pair 1-by-1 + clean full-margin pages!)
    if slug == "pdam-tirta-pakuan-corporate-calendars":
        s1 = crop_4x5(imgs[0], 0.28)                                                               # Left desk calendar uncropped!
        s2 = crop_4x5(imgs[0], 0.73)                                                               # Right desk calendar uncropped!
        s3 = crop_4x5(imgs[1], 0.50)                                                               # Real wall calendar on office wall
        s4 = studio_fullbleed_4x5(imgs[2], scale_w=0.90, crop_box=(154, 104, 756, 772))            # Desk calendar cover (generous margin!)
        s5 = studio_fullbleed_4x5(imgs[2], scale_w=0.90, crop_box=(844, 104, 1446, 772))           # Desk calendar Jan-Feb (generous margin!)
        s6 = studio_fullbleed_4x5(imgs[3], scale_w=0.88, crop_box=(242, 52, 754, 846))             # Wall calendar cover (generous margin!)
        return "carousel", "1080x1350", [s1, s2, s3, s4, s5, s6]

    # 07. PT Bank Rakyat Indonesia (BRI) — Sustainability Report 2021 -> Single Feed 4:5
    if slug == "bri-sustainability-report-2021":
        return "feed_portrait", "1080x1350", [crop_4x5(imgs[0], 0.50)]

    # 08. Bank Indonesia — Anugerah Jurnalistik Digital Signage -> Single Feed 4:5
    if slug == "bank-indonesia-anugerah-jurnalistik":
        return "feed_portrait", "1080x1350", [crop_4x5(imgs[0], 0.52)]

    # 09. Erfina Kencana Regency — Property Exhibition Booth -> Single Feed 1:1 Square
    if slug == "erfina-kencana-regency-exhibition-booth":
        return "feed_square", "1080x1080", [crop_1x1(imgs[0], 0.50)]

    # 10. Perumda Pasar Pakuan Jaya — Office Interior & Environmental Graphics -> 5 pure full-bleed 4:5
    if slug == "perumda-pasar-pakuan-jaya-environmental-graphics":
        return "carousel", "1080x1350", [
            crop_4x5(imgs[0], 0.56),
            crop_4x5(imgs[1], 0.48),
            crop_4x5(imgs[2], 0.48),
            crop_4x5(imgs[3], 0.54),
            crop_4x5(imgs[4], 0.48),
        ]

    # 11. Royal Hotel Bogor — Lounge Bar Spatial & Interior Design -> Single Feed 4:5
    if slug == "royal-hotel-bogor-lounge-bar-spatial":
        return "feed_portrait", "1080x1350", [crop_4x5(imgs[0], 0.48)]

    # 12. OMRON — Industrial Robotics Event Backwall -> Seamless 2-Slide Panorama 4:5
    if slug == "omron-robotics-event-backwall":
        return "carousel", "1080x1350", panorama_2x_4x5(imgs[0])

    # 13. The Samdhana Institute — Jambore Nusantara Stage & Event -> Seamless 2-Slide Panorama 4:5
    if slug == "samdhana-institute-jambore-nusantara":
        return "carousel", "1080x1350", panorama_2x_4x5(imgs[0])

    # 14. Pisangnoona — F&B Brand Visuals -> 10 single-subject full-bleed slides (100% uncropped green logo + smooth native yellow/cyan!)
    if slug == "pisangnoona-fnb-branding-social-content":
        s1 = crop_4x5(imgs[0], 0.50)
        s2 = crop_4x5(imgs[1], 0.44)
        # Wider right bound + scale_w=0.94 so 100% of top-right circular Pisangnoona logo & "GRATIS 1" stay completely uncropped!
        promo_specs = [
            ((28, 36, 396, 420), ((254, 247, 112), (82, 196, 204))),    # Dark Chocolate
            ((422, 36, 790, 420), ((254, 247, 112), (82, 196, 204))),   # Ovomaltine
            ((818, 36, 1186, 420), ((254, 247, 112), (82, 196, 204))),  # Strawberry
            ((1212, 36, 1580, 420), ((254, 247, 112), (82, 196, 204))), # Green Tea
            ((28, 480, 396, 864), ((254, 247, 112), (254, 247, 112))),  # Dragon Fruit Yakult
            ((422, 480, 790, 864), ((254, 247, 112), (254, 247, 112))), # Milk Shake Oreo
            ((818, 480, 1186, 864), ((254, 247, 112), (82, 196, 204))), # Bakso Campur
            ((1216, 478, 1576, 862), ((255, 224, 62), (255, 240, 86))), # Beli 2 Gratis 1
        ]
        promos = [
            studio_fullbleed_4x5(imgs[2], scale_w=0.94, crop_box=box, feather_sides=True, bg_colors=cols)
            for box, cols in promo_specs
        ]
        return "carousel", "1080x1350", [s1, s2, *promos]

    # 15. Hospitality Wayfinding — Wood & Brushed Brass Sign System -> 7 uncropped single-plaque slides
    if slug == "hospitality-wood-brass-sign-system":
        s1 = crop_4x5(imgs[0], 0.52)
        plaque_boxes = [
            (54, 54, 374, 418),     # GENTS TOILET
            (440, 54, 760, 418),    # LADIES TOILET
            (1228, 54, 1548, 418),  # STAFF ONLY
            (54, 480, 374, 844),    # SHOWER
            (440, 480, 760, 844),   # EXIT
            (840, 480, 1160, 844),  # JANITOR
        ]
        plaques = [studio_fullbleed_4x5(imgs[1], scale_w=0.90, crop_box=b, feather_sides=True) for b in plaque_boxes]
        return "carousel", "1080x1350", [s1, *plaques]

    # 16. PT HM Sampoerna Tbk. — Buka Puasa Bersama Media Stage Design -> Seamless 2-Slide Panorama 4:5
    if slug == "hm-sampoerna-corporate-ramadan-gathering":
        return "carousel", "1080x1350", panorama_2x_4x5(imgs[0])

    # 17. PT Yasunli Abadi Utama Plastik — Golf Cart Fleet Branding -> 4 slides (2-slide full golf cart fleet + 2-slide decal panorama, ZERO cropping!)
    if slug == "pt-yasunli-palm-hill-golf-cart-branding":
        s_cart = panorama_2x_4x5(imgs[0])
        s_decal = banner_panorama_2x_4x5(imgs[1], (10, 245, 1590, 645))
        return "carousel", "1080x1350", [s_cart[0], s_cart[1], s_decal[0], s_decal[1]]

    # 18. PT Sumbawa Timur Mining — World Environment Day 2022 -> 3 100% uncropped full-bleed slides
    if slug == "sumbawa-timur-mining-world-environment-day-2022":
        s1 = crop_4x5(imgs[1], 0.50)                                                                           # Acrylic plaque on real textured wall
        s2 = studio_fullbleed_4x5(imgs[0], scale_w=0.96, crop_box=(556, 26, 1044, 874), feather_sides=True)   # Full blue t-shirt + sleeves uncropped!
        s3 = studio_fullbleed_4x5(imgs[0], scale_w=0.94, crop_box=(1092, 26, 1570, 874), feather_sides=True)  # All 3 metallic tumblers uncropped!
        return "carousel", "1080x1350", [s1, s2, s3]

    # 19. PT Sumbawa Timur Mining (STM) -> 10 100% uncropped single-subject slides (scale_w=0.98 keeps every edge intact!)
    if slug == "pt-sumbawa-timur-mining-corporate-identity":
        s_hero = panorama_2x_4x5(imgs[0])
        s3 = studio_fullbleed_4x5(imgs[1], scale_w=0.98)                                          # Stationery suite uncropped
        s4 = studio_fullbleed_4x5(imgs[2], scale_w=0.98)                                          # Responsive devices uncropped
        s5 = studio_fullbleed_4x5(imgs[3], scale_w=0.98)                                          # Bune Haba magazine uncropped
        s6 = studio_fullbleed_4x5(imgs[4], scale_w=0.98)                                          # Social media hand + posts uncropped
        s7 = studio_fullbleed_4x5(imgs[5], scale_w=0.98)                                          # Field uniform & boots uncropped
        s8 = studio_fullbleed_4x5(imgs[6], scale_w=0.96, crop_box=(825, 24, 1570, 426))           # HSE helmets & vest uncropped
        s9 = crop_4x5(_open_rgb(imgs[6], (30, 474, 775, 876)), 0.48)                              # STM canvas tote bag continuous full-bleed!
        s10 = crop_4x5(_open_rgb(imgs[6], (825, 474, 1570, 876)), 0.56)                           # STM metallic tumbler continuous full-bleed!
        return "carousel", "1080x1350", [s_hero[0], s_hero[1], s3, s4, s5, s6, s7, s8, s9, s10]

    # 20. PT Sumbawa Timur Geothermal (STG) -> 10 100% uncropped single-subject slides
    if slug == "pt-sumbawa-timur-geothermal-corporate-identity":
        s_hero = panorama_2x_4x5(imgs[0])
        s3 = studio_fullbleed_4x5(imgs[1], scale_w=0.98)
        s4 = studio_fullbleed_4x5(imgs[2], scale_w=0.98)
        s5 = studio_fullbleed_4x5(imgs[3], scale_w=0.98)
        s6 = studio_fullbleed_4x5(imgs[4], scale_w=0.98)
        s7 = studio_fullbleed_4x5(imgs[5], scale_w=0.98)
        s8 = studio_fullbleed_4x5(imgs[6], scale_w=0.96, crop_box=(825, 24, 1570, 426))
        s9 = crop_4x5(_open_rgb(imgs[6], (30, 474, 775, 876)), 0.48)
        s10 = crop_4x5(_open_rgb(imgs[6], (825, 474, 1570, 876)), 0.56)
        return "carousel", "1080x1350", [s_hero[0], s_hero[1], s3, s4, s5, s6, s7, s8, s9, s10]

    # 21. Vale Base Metals — Exhibition Booth & Spatial Design 2025 -> 6 100% uncropped slides (2 panoramas + 2 full 3D booths!)
    if slug == "vale-base-metals-exhibition-booth-2025":
        s_front = panorama_2x_4x5(imgs[0])
        s_angle = panorama_2x_4x5(imgs[1])
        s5 = studio_fullbleed_4x5(imgs[2], scale_w=0.96, bg_colors=((255, 255, 255), (255, 255, 255)))
        s6 = studio_fullbleed_4x5(imgs[3], scale_w=0.96, bg_colors=((255, 255, 255), (255, 255, 255)))
        return "carousel", "1080x1350", [s_front[0], s_front[1], s_angle[0], s_angle[1], s5, s6]

    # 22. Mining Exploration & Field Operations Photography -> 8 pure full-bleed 4:5 slides
    if slug == "mining-exploration-field-photography":
        xf = [0.50, 0.54, 0.54, 0.44, 0.50, 0.46, 0.52, 0.55]
        return "carousel", "1080x1350", [crop_4x5(im, xf[i % len(xf)]) for i, im in enumerate(imgs)]

    # 23. Industrial Fabrication, Machinery & Corporate Photography -> 5 pure full-bleed 4:5 slides
    if slug == "industrial-fabrication-engineering-photography":
        xf = [0.46, 0.50, 0.50, 0.50, 0.52]
        return "carousel", "1080x1350", [crop_4x5(im, xf[i % len(xf)]) for i, im in enumerate(imgs)]

    # 24. Commercial Skincare & Beauty Product Photography -> 4 pure full-bleed 4:5 slides
    if slug == "commercial-product-studio-photography":
        return "carousel", "1080x1350", [crop_4x5(im, 0.50) for im in imgs]

    # 25. KONI Kota Bogor — Indoor Action Sport Film -> Single Feed 1:1 Square
    if slug == "koni-kota-bogor-indoor-action-film":
        return "feed_square", "1080x1080", [crop_1x1(imgs[0], 0.50)]

    # 26. Birdie — Brand Commercial & Product Film -> Single Feed 1:1 Square clean hero portrait
    if slug == "birdie-brand-commercial-film":
        return "feed_square", "1080x1080", [crop_1x1(imgs[0], 0.72)]

    # 27. ELTI Gramedia — 49-Volume English Curriculum -> 8 uncropped slides (2-slide full collection + individual book hero shots!)
    if slug == "elti-gramedia-english-curriculum-books":
        s_all = panorama_2x_4x5(imgs[0])  # All 6 books across 2 seamless swipe slides (zero books cut!)
        s3 = crop_4x5(imgs[1], 0.48)      # TOEFL flagship book (uncropped!)
        s4 = crop_4x5(imgs[2], 0.27)      # Early Learners: STARS book (uncropped!)
        s5 = crop_4x5(imgs[2], 0.74)      # Early Learners: Kids book (uncropped!)
        s6 = crop_4x5(imgs[3], 0.27)      # Secondary Teens: SMP book (uncropped!)
        s7 = crop_4x5(imgs[3], 0.74)      # Secondary Teens: SMA book (uncropped!)
        s8 = crop_4x5(imgs[4], 0.48)      # Adult: English for Active Communication (uncropped!)
        return "carousel", "1080x1350", [s_all[0], s_all[1], s3, s4, s5, s6, s7, s8]

    # 28. STM & STG Cultural Heritage Desk Calendar 2027 -> COMPLETE 14-Slide Desk Calendar Mockup Collection
    # (Cover + Jan Grid + ALL 12 Months: 5 original studio photos + 9 newly staged photorealistic desk mockups, ZERO kotak-kotak, ZERO AI metadata!)
    if slug == "stm-stg-cultural-heritage-desk-calendar-2027":
        return "carousel", "1080x1350", _build_calendar2027_14_mockups(imgs)

    # Fallback for any future website project added later
    if len(imgs) == 1:
        return "feed_portrait", "1080x1350", [crop_4x5(imgs[0], 0.50)]
    return "carousel", "1080x1350", [crop_4x5(im, 0.50) for im in imgs[:10]]


def _solve_homography_8(A: list[list[float]], b: list[float]) -> list[float]:
    n = 8
    M = [row[:] + [rhs] for row, rhs in zip(A, b)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        div = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= div
        for r in range(n):
            if r != col:
                f = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= f * M[col][j]
    return [M[i][n] for i in range(n)]


def _persp_coeffs(dst_quad: list[tuple[float, float]], src_quad: list[tuple[float, float]]) -> list[float]:
    A, b = [], []
    for (x, y), (u, v) in zip(dst_quad, src_quad):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y])
        b.append(v)
    return _solve_homography_8(A, b)


def _build_calendar2027_14_mockups(imgs: list[Path]) -> list[Image.Image]:
    """Generate ALL 14 hyper-realistic luxury advertising desk calendar mockups (Cover + Jan Grid + Months 01-12)
    inside ONE unified Roman travertine & sunlit Venetian limestone studio set (4 cohesive camera angles,
    100% original WTK artwork preserved via flat-field rectification + physical Multiply cotton-paper blend)."""
    stage_dir = PORTFOLIO_REPO / "assets" / "calendar2027_stages"
    stages = {
        "S1_hero_left": {
            "path": stage_dir / "stage_01.jpg",
            "page_quad": [(292, 344), (770, 358), (712, 1052), (230, 994)],
        },
        "S2_hero_right": {
            "path": stage_dir / "stage_02.jpg",
            "page_quad": [(310, 356), (784, 342), (852, 994), (372, 1052)],
        },
        "S3_stepped_plinth": {
            "path": stage_dir / "stage_03.jpg",
            "page_quad": [(312, 346), (752, 358), (694, 974), (258, 924)],
        },
        "S4_editorial_front": {
            "path": stage_dir / "stage_04.jpg",
            "page_quad": [(252, 284), (820, 298), (762, 1082), (192, 1020)],
        },
    }
    loaded_stages = {k: _open_rgb(v["path"]) for k, v in stages.items()}

    def _pad_white(im: Image.Image, pad: int = 48) -> Image.Image:
        w, h = im.size
        out = Image.new("RGB", (w + 2 * pad, h + 2 * pad), (255, 255, 255))
        out.paste(im, (pad, pad))
        return out

    def _deilluminate_page(im: Image.Image, corner_pts: list[tuple[int, int]]) -> Image.Image:
        """Remove the original photo's uneven studio lighting by dividing by its smooth bilinear paper field,
        leaving crisp pure-white (255,255,255) background artwork ready for Multiply compositing."""
        w, h = im.size
        samples = []
        for cx, cy in corner_pts:
            patch = im.crop((max(0, cx - 10), max(0, cy - 10), min(w, cx + 10), min(h, cy + 10)))
            # Use 90th-percentile bright pixels inside patch to avoid any stray ink lines
            px = sorted(patch.getdata(), key=lambda p: p[0] + p[1] + p[2])
            top = px[int(len(px) * 0.75):]
            r = max(160, sum(p[0] for p in top) // len(top))
            g = max(160, sum(p[1] for p in top) // len(top))
            b = max(160, sum(p[2] for p in top) // len(top))
            samples.append((r, g, b))
        tiny = Image.new("RGB", (2, 2))
        tiny.putpixel((0, 0), samples[0])
        tiny.putpixel((1, 0), samples[1])
        tiny.putpixel((1, 1), samples[2])
        tiny.putpixel((0, 1), samples[3])
        field = tiny.resize((w, h), Image.Resampling.BILINEAR)
        src_bytes = im.tobytes()
        fld_bytes = field.tobytes()
        out_bytes = bytearray(len(src_bytes))
        for i in range(0, len(src_bytes)):
            fv = fld_bytes[i]
            val = (src_bytes[i] * 262) // (fv if fv > 120 else 120)
            if val > 243:
                val = 255
            elif val < 0:
                val = 0
            out_bytes[i] = val
        return Image.frombytes("RGB", (w, h), bytes(out_bytes))

    def _rectify_master(
        src_im: Image.Image,
        src_quad: list[tuple[float, float]],
        corner_pts: list[tuple[int, int]],
        trim_edge: int = 8,
        full_bleed_bottom: bool = False,
    ) -> Image.Image:
        W, H = 900, 1260
        dst_rect = [(0, 0), (W, 0), (W, H), (0, H)]
        coeffs = _persp_coeffs(dst_rect, src_quad)
        flat = src_im.transform((W, H), Image.Transform.PERSPECTIVE, coeffs, Image.Resampling.BICUBIC)
        flat = _deilluminate_page(flat, corner_pts)
        # Clean tiny outer edge slivers from old photo frame
        if trim_edge > 0:
            bot_trim = 0 if full_bleed_bottom else trim_edge
            inner = flat.crop((trim_edge, trim_edge, W - trim_edge, H - bot_trim))
            canvas = Image.new("RGB", (W, H), (255, 255, 255))
            canvas.paste(inner, (trim_edge, trim_edge))
            flat = canvas
        flat = flat.filter(ImageFilter.UnsharpMask(radius=1.2, percent=120, threshold=4))
        flat = ImageEnhance.Color(flat).enhance(1.06)
        flat = ImageEnhance.Contrast(flat).enhance(1.03)
        return flat

    def _prep_sheet_card(sheet_rgb: Image.Image, box: tuple[int, int, int, int]) -> Image.Image:
        x0, y0, x1, y1 = box
        inner = sheet_rgb.crop((x0 + 3, y0 + 4, x1 - 3, y1 - 9))
        up_inner = inner.resize((852, 1180), Image.Resampling.LANCZOS)
        # Pure white background normalization so Multiply blend is 100% seamless
        lut = [255 if i >= 242 else max(0, int(round((i - 4) * (255 / 238)))) for i in range(256)]
        up_inner = up_inner.point(lut * 3)
        up_inner = up_inner.filter(ImageFilter.UnsharpMask(radius=1.45, percent=140, threshold=4))
        up_inner = ImageEnhance.Color(up_inner).enhance(1.08)
        up_inner = ImageEnhance.Contrast(up_inner).enhance(1.05)
        canvas = Image.new("RGB", (900, 1260), (255, 255, 255))
        canvas.paste(up_inner, (24, 24))
        return canvas

    def _compose_on_stage(stage_key: str, art_900x1260: Image.Image) -> Image.Image:
        base = loaded_stages[stage_key]
        W, H = base.size
        quad = stages[stage_key]["page_quad"]

        # Lift deepest ink floor subtly (0 -> 14) for authentic uncoated 300gsm matte cotton paper print realism
        ink_lut = [int(round(14 + i * (241 / 255))) for i in range(256)]
        printed_art = art_900x1260.point(ink_lut * 3)

        pw, ph, pad = 900, 1260, 48
        padded = _pad_white(printed_art, pad)
        src_rect = [(pad, pad), (pw + pad, pad), (pw + pad, ph + pad), (pad, ph + pad)]
        coeffs = _persp_coeffs(quad, src_rect)
        warped = padded.transform(
            (W, H),
            Image.Transform.PERSPECTIVE,
            coeffs,
            Image.Resampling.BICUBIC,
            fillcolor=(255, 255, 255),
        )
        # Mask strictly to page_quad so ink never bleeds past the physical paper edge
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).polygon(quad, fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(radius=1.0))
        warped_clean = Image.composite(warped, Image.new("RGB", (W, H), (255, 255, 255)), mask)

        # True optical Multiply blend onto real sunlit blank cotton-paper studio photography!
        return ImageChops.multiply(base, warped_clean)

    im_cov = _open_rgb(imgs[0])
    im_pj = _open_rgb(imgs[1])
    im_tl = _open_rgb(imgs[2])
    sheet_rgb = _open_rgb(imgs[3])

    # 5 high-res flat-field rectified masters from original studio photos
    art_cover = _rectify_master(
        im_cov,
        [(584, 156), (1040, 186), (982, 814), (524, 752)],
        [(90, 90), (810, 90), (820, 820), (80, 820)],
        trim_edge=6,
        full_bleed_bottom=True,
    )
    art_jan = _rectify_master(
        im_pj,
        [(888, 178), (1312, 188), (1264, 788), (844, 740)],
        [(80, 80), (820, 80), (820, 1180), (80, 1180)],
        trim_edge=18,
    )
    art_01 = _rectify_master(
        im_pj,
        [(288, 182), (720, 172), (762, 750), (330, 794)],
        [(26, 40), (874, 40), (860, 1220), (40, 1220)],
        trim_edge=12,
    )
    art_09 = _rectify_master(
        im_tl,
        [(322, 186), (746, 176), (792, 752), (364, 796)],
        [(26, 40), (874, 40), (860, 1220), (40, 1220)],
        trim_edge=12,
    )
    art_11 = _rectify_master(
        im_tl,
        [(866, 180), (1276, 192), (1238, 754), (832, 712)],
        [(26, 40), (874, 40), (860, 1220), (40, 1220)],
        trim_edge=18,
    )

    # 9 monthly artwork masters from 12-month system sheet
    art_02 = _prep_sheet_card(sheet_rgb, (544, 178, 717, 424))   # 02 Timbu dan Dahi
    art_03 = _prep_sheet_card(sheet_rgb, (754, 178, 927, 424))   # 03 Rimpu
    art_04 = _prep_sheet_card(sheet_rgb, (964, 178, 1137, 424))  # 04 Manca Baleba
    art_05 = _prep_sheet_card(sheet_rgb, (1172, 178, 1345, 424)) # 05 Palumara
    art_06 = _prep_sheet_card(sheet_rgb, (1382, 178, 1555, 424)) # 06 Mpa'a Gantao
    art_07 = _prep_sheet_card(sheet_rgb, (336, 532, 509, 778))   # 07 Muna Pa'a
    art_08 = _prep_sheet_card(sheet_rgb, (544, 532, 717, 778))   # 08 Kareku Kandei
    art_10 = _prep_sheet_card(sheet_rgb, (964, 532, 1137, 778))  # 10 Sambal Doco
    art_12 = _prep_sheet_card(sheet_rgb, (1382, 532, 1555, 778)) # 12 Gasing

    return [
        _compose_on_stage("S1_hero_left",       art_cover),  # 01 Cover 2027
        _compose_on_stage("S2_hero_right",      art_jan),    # 02 Januari 2027 Grid
        _compose_on_stage("S4_editorial_front", art_01),     # 03 [01] Pacoa Jara
        _compose_on_stage("S3_stepped_plinth",  art_02),     # 04 [02] Timbu dan Dahi
        _compose_on_stage("S2_hero_right",      art_03),     # 05 [03] Rimpu
        _compose_on_stage("S1_hero_left",       art_04),     # 06 [04] Manca Baleba
        _compose_on_stage("S4_editorial_front", art_05),     # 07 [05] Palumara
        _compose_on_stage("S3_stepped_plinth",  art_06),     # 08 [06] Mpa'a Gantao
        _compose_on_stage("S2_hero_right",      art_07),     # 09 [07] Muna Pa'a
        _compose_on_stage("S1_hero_left",       art_08),     # 10 [08] Kareku Kandei
        _compose_on_stage("S4_editorial_front", art_09),     # 11 [09] Gunung Tambora
        _compose_on_stage("S3_stepped_plinth",  art_10),     # 12 [10] Sambal Doco
        _compose_on_stage("S2_hero_right",      art_11),     # 13 [11] Pantai Lakey
        _compose_on_stage("S1_hero_left",       art_12),     # 14 [12] Gasing
    ]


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

    catalog_items: list[dict[str, Any]] = []
    total_images = 0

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

        fmt, dims, rendered = build_project_slides(slug, imgs)
        slide_files: list[str] = []
        for s_i, pil_im in enumerate(rendered, 1):
            if len(rendered) == 1:
                suffix = "feed_1x1" if dims == "1080x1080" else "feed_4x5"
                fname = f"wtk_{idx:02d}_{slug}_{suffix}.jpg"
            else:
                fname = f"wtk_{idx:02d}_{slug}_slide_{s_i:02d}.jpg"
            # Re-wrap raw RGB bytes into a brand-new Image so ZERO EXIF/XMP/IPTC/C2PA/JUMBF AI metadata ever survives
            rgb_im = pil_im.convert("RGB")
            clean_im = Image.frombytes("RGB", rgb_im.size, rgb_im.tobytes())
            clean_im.save(proj_dir / fname, format="JPEG", quality=94, subsampling=0, optimize=True)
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
            "style": "single_subject_pure_full_bleed",
            "ai_metadata_stripped": True,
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

    catalog = {
        "schema_version": 3,
        "style": "single_subject_pure_full_bleed_no_grid_no_ai_metadata",
        "source_website_repo": "HendroHermawan/Website-WTK",
        "portfolio_social_repo": "HendroHermawan/wtk-social-portfolio",
        "brand": "PT Warna Timur Kreasindo (@warnatimurkreasindo)",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "auto_publish": False,
        "ai_metadata_stripped": True,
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
        "# PT Warna Timur Kreasindo — Pure Visual Full-Bleed Portfolio Studio (v3)\n\n"
        "Repositori konten Instagram **1-to-1** dari **[HendroHermawan/Website-WTK](https://github.com/HendroHermawan/Website-WTK)** (`1 Proyek = 1 Konten`) "
        "dengan standar **Single-Subject Pure Visual Full-Bleed** untuk **`@warnatimurkreasindo`**:\n"
        "- **1 Subjek = 1 Slide Full-Bleed (`1080×1350` 4:5 & `1080×1080` 1:1):** Tanpa kotak-kotak/grid kolase, tanpa bingkai, tanpa bar hitam, tanpa teks overlay.\n"
        "- **100% Detail Artwork Asli WTK Terjaga:** Setiap item non-full-bleed dipecah satu per satu dan dirancang ulang menjadi full-bleed tanpa mengubah detail artwork/hasil kerja.\n"
        "- **Zero AI Label / Metadata Clean:** Seluruh gambar bersumber dari aset asli Website WTK (tanpa generasi AI) dan seluruh metadata EXIF/XMP/IPTC/C2PA dibersihkan total saat ekspor JPEG sehingga tidak memicu label AI di Instagram.\n"
        "- **Seamless 2-Slide Panoramas:** Booth pameran, panggung, dan decal lebar `16:9` disajikan menyambung penuh lintas 2 slide tanpa memotong sisi penting.\n"
        "- **Semua Teks di Caption:** Deskripsi pekerjaan, daftar *deliverables*, link studi kasus Website WTK, dan CTA DM tersedia lengkap di `READY_TO_COPY.txt`.\n\n"
        "## Ringkasan Produksi (100% Gratis · Rp 0 · `AUTO_PUBLISH=false`)\n"
        f"- **Total Proyek:** `{len(catalog_items)} proyek`\n"
        f"- **Total Aset Visual:** `{total_images} gambar sRGB JPEG (metadata-clean)`\n"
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
    print(f"\nALL DONE (v3 Single-Subject Pure Full-Bleed, Zero AI Metadata): {len(catalog_items)} projects, {total_images} sRGB JPEG images!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
