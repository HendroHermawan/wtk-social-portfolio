#!/usr/bin/env python3
"""Build 1-to-1 Instagram Feed & Carousel portfolio packs for ALL 28 published projects in Website-WTK.

Follows the `wtk-website-portfolio-social` skill (100% Free / Rp 0):
- Source of truth: HendroHermawan/Website-WTK/data/cms-content.json + public/images/wtk/
- 1 Project = 1 Content Pack (exact real photos, zero crop, zero fabricated metrics/claims)
- Adaptive formats & dimensions:
    * Multi-photo projects (2-8 images) -> 1080x1350 (4:5) Portrait Carousel (3-6 slides)
    * Single-photo non-video projects   -> 1080x1350 (4:5) Portrait Editorial Feed
    * Videography film projects         -> 1080x1080 (1:1) Dark Cinema Square Feed
- Website-to-Instagram visual continuity:
    * Alternates Website-WTK Light Editorial (#F7F6F3) and Deep Editorial Dark (#0E0E0D)
    * Unified WTK Set A spectrum hairline (#2EB0E0 -> #D83832 -> #F4D414) & Set A logos ONLY
- Tailored Indonesian main caption + aligned English copy + Website-WTK link + hashtags per project
- AUTO_PUBLISH=false (status="review" until owner confirms manual posting)
"""

from __future__ import annotations

import base64
import html
import io
import json
import mimetypes
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from PIL import Image
from playwright.sync_api import sync_playwright

WORKSPACE = Path("/home/antigravity")
WEBSITE_REPO = WORKSPACE / "HendroHermawan/Website-WTK"
PORTFOLIO_REPO = WORKSPACE / "HendroHermawan/wtk-social-portfolio"
FONTS_DIR = WORKSPACE / "assets/fonts"
LOGO_LIGHT = WORKSPACE / "knowledge_base/references/WTK_SHOWREAL/WTK_FC@4x.png"
LOGO_DARK = WORKSPACE / "knowledge_base/references/WTK_SHOWREAL/WTK_FC_White Letter@4x.png"
WEBSITE_BASE_URL = "https://website-wtk.vercel.app/work"
RAW_BASE_URL = "https://raw.githubusercontent.com/HendroHermawan/wtk-social-portfolio/main"

# Curated 100% factual Indonesian copy per Website-WTK project slug (no fabricated metrics/claims)
ID_COPY: dict[str, dict[str, Any]] = {
    "bni-loyalty-golf-tournament": {
        "hook_id": "Identitas turnamen golf korporasi yang menyatu dari panggung utama hingga merchandise peserta.",
        "brief_id": "PT Warna Timur Kreasindo merancang sistem identitas acara yang utuh untuk BNI Asset Management Golf Tournament 2022 di Sentul Highlands Golf Club—menyatukan curved backdrop, meja registrasi, polo & apparel, hingga merchandise eksklusif peserta.",
        "cta_kw": "EVENT",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#EventBranding", "#BNIAssetManagement", "#GolfTournament", "#BrandIdentity", "#PortfolioWTK"],
    },
    "birdie-exhibition-booth-commercial-photography": {
        "hook_id": "Menyatukan ruang pameran 3×3m, pop-up counter, dan fotografi lookbook komersial dalam satu karakter brand.",
        "brief_id": "Untuk koleksi urban backpack Birdie, WTK menghadirkan booth pameran 3×3m, pop-up activation counter, serta seri fotografi lifestyle komersial 16:9 yang siap digunakan untuk lookbook, pameran, dan kampanye digital.",
        "cta_kw": "BOOTH",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#ExhibitionBooth", "#CommercialPhotography", "#Lookbook", "#ProductPhotography", "#PortfolioWTK"],
    },
    "pt-masmindo-dwi-area-corporate-identity": {
        "hook_id": "Satu identitas korporasi yang konsisten dari signage lobi hingga armada operasional lapangan.",
        "brief_id": "PT Warna Timur Kreasindo membangun implementasi identitas visual menyeluruh untuk PT Masmindo Dwi Area (MDA)—mencakup wall signage lobi, booth pameran, template media sosial, stationery eksekutif, perlengkapan safety, dan livery kendaraan operasional.",
        "cta_kw": "BRAND",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#CorporateIdentity", "#MiningBranding", "#FleetBranding", "#ExhibitionDesign", "#PortfolioWTK"],
    },
    "one-six-two-brand-identity-apparel": {
        "hook_id": "Identitas streetwear tegas dari signage fasad hingga grafis apparel, skateboard deck, dan kemasan kirim.",
        "brief_id": "Untuk ONE SIX TWO, WTK merancang sistem identitas brand yang berani—diterapkan pada signage gedung, emblem emboss, grid kampanye media sosial, grafis apparel, papan skateboard, hingga packaging dan lakban bermerek.",
        "cta_kw": "BRAND",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#BrandIdentity", "#StreetwearBranding", "#PackagingDesign", "#SocialCampaign", "#PortfolioWTK"],
    },
    "aspgi-golf-superintendent-seminar-identity": {
        "hook_id": "Seluruh perangkat visual seminar nasional dirancang dalam satu sistem yang rapi dan berwibawa.",
        "brief_id": "WTK dipercaya menangani identitas visual acara Asosiasi Superintendent Padang Golf Indonesia (ASPGI), mencakup backdrop panggung ballroom, buku prosiding, sertifikat, brosur, topi, apparel, tote bag, serta lanyard peserta resmi.",
        "cta_kw": "EVENT",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#EventIdentity", "#StageBackdrop", "#CorporateEvent", "#PrintCollateral", "#PortfolioWTK"],
    },
    "pdam-tirta-pakuan-corporate-calendars": {
        "hook_id": "Kalender korporasi berkarakter melalui fotografi editorial karyawan dan sentuhan ilustrasi cat air.",
        "brief_id": "PT Warna Timur Kreasindo merancang Kalender Meja 20×20 cm dan Kalender Dinding dwi-bulanan 40×60 cm untuk PDAM Tirta Pakuan Kota Bogor—memadukan pemotretan editorial tim, olahan visual cat air, dan tata letak siap cetak yang rapi.",
        "cta_kw": "EDITORIAL",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#CorporateCalendar", "#EditorialDesign", "#PrintPublication", "#Bogor", "#PortfolioWTK"],
    },
    "bri-sustainability-report-2021": {
        "hook_id": "Menerjemahkan komitmen ESG korporasi ke dalam publikasi laporan keberlanjutan yang jernih dan berkelas.",
        "brief_id": "WTK mengerjakan desain editorial dan tata letak publikasi eksekutif untuk Sustainability Report 2021 PT Bank Rakyat Indonesia (Persero) Tbk.—menghadirkan struktur baca yang teratur dan penceritaan visual ESG yang mudah dipahami.",
        "cta_kw": "COMPRO",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#SustainabilityReport", "#EditorialDesign", "#CorporatePublication", "#ESGCommunication", "#PortfolioWTK"],
    },
    "bank-indonesia-anugerah-jurnalistik": {
        "hook_id": "Key visual kelembagaan dan digital signage totem yang tegas untuk ajang penghargaan tingkat nasional.",
        "brief_id": "Untuk program Anugerah Jurnalistik Bank Indonesia, WTK merancang key visual utama serta tampilan digital signage totem dan materi komunikasi acara yang selaras dengan karakter resmi institusi.",
        "cta_kw": "EVENT",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#CorporateCommunication", "#DigitalSignage", "#KeyVisual", "#EventBranding", "#PortfolioWTK"],
    },
    "erfina-kencana-regency-exhibition-booth": {
        "hook_id": "Booth pameran atrium mal yang dirancang untuk menarik perhatian dan memudahkan sesi konsultasi properti.",
        "brief_id": "PT Warna Timur Kreasindo merancang custom mall exhibition booth dan grafis ruang untuk Erfina Kencana Regency—memadukan area display hunian dengan zona konsultasi yang nyaman di tengah atrium mal.",
        "cta_kw": "BOOTH",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#ExhibitionBooth", "#PropertyBranding", "#SpatialDesign", "#BoothDesign", "#PortfolioWTK"],
    },
    "perumda-pasar-pakuan-jaya-environmental-graphics": {
        "hook_id": "Menghidupkan ruang kantor dan koridor instansi melalui grafis lingkungan dan seri fotografi tematik.",
        "brief_id": "WTK menata interior environmental graphics kantor pusat Perumda Pasar Pakuan Jaya Kota Bogor—meliputi grafis dinding lobi resepsionis, panel visi-misi, seri fotografi tematik berbingkai, hingga garis grafis dan penunjuk arah koridor.",
        "cta_kw": "SPATIAL",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#EnvironmentalGraphics", "#OfficeBranding", "#Wayfinding", "#SpatialDesign", "#PortfolioWTK"],
    },
    "royal-hotel-bogor-lounge-bar-spatial": {
        "hook_id": "Atmosfer ruang hospitality modern yang hangat lewat konsep bar counter kustom dan tata cahaya terarah.",
        "brief_id": "Untuk area lounge Royal Hotel Bogor, PT Warna Timur Kreasindo mengembangkan konsep desain spasial hospitality, custom bar counter, serta arahan material dan pencahayaan interior yang elegan.",
        "cta_kw": "SPATIAL",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#HospitalityDesign", "#InteriorConcept", "#SpatialDesign", "#Bogor", "#PortfolioWTK"],
    },
    "omron-robotics-event-backwall": {
        "hook_id": "Backwall seminar otomasi industri yang bersih, tajam, dan siap produksi skala besar.",
        "brief_id": "PT Warna Timur Kreasindo merancang identitas visual acara dan desain backwall panggung skala besar untuk seminar Industrial Robotics OMRON Indonesia—menjaga ketajaman pesan teknologi di ruang acara korporasi.",
        "cta_kw": "EVENT",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#EventBackwall", "#CorporateSeminar", "#IndustrialBranding", "#LargeFormatPrint", "#PortfolioWTK"],
    },
    "samdhana-institute-jambore-nusantara": {
        "hook_id": "Panggung utama 5×3 meter dan sistem visual acara yang mengangkat semangat kebersamaan Nusantara.",
        "brief_id": "WTK mengerjakan desain main stage backdrop 5×3 meter, key visual utama, standing banner, dan kelengkapan visual acara Jambore Nusantara untuk The Samdhana Institute.",
        "cta_kw": "EVENT",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#StageDesign", "#EventVisual", "#KeyVisual", "#CorporateCommunication", "#PortfolioWTK"],
    },
    "pisangnoona-fnb-branding-social-content": {
        "hook_id": "Visual F&B yang segar dan menggugah—menyatu dari menu akrilik kafe hingga kampanye promo Instagram.",
        "brief_id": "Untuk Pisangnoona Karawang, WTK merancang menu signage akrilik, flyer promosi meja A5, kartu visual foto produk, serta rangkaian konten promo Instagram Story & Feed yang seragam.",
        "cta_kw": "FNB",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#FnBBranding", "#MenuDesign", "#SocialMediaCampaign", "#UMKMNaikKelas", "#PortfolioWTK"],
    },
    "hospitality-wood-brass-sign-system": {
        "hook_id": "Sistem wayfinding kayu mahoni dan kuningan brushed yang mempertegas kelas ruang hospitality.",
        "brief_id": "PT Warna Timur Kreasindo merancang sistem penunjuk arah (wayfinding sign system) lengkap dengan keluarga piktogram kustom dan spesifikasi material kayu gelap serta plat kuningan untuk area resor dan perhotelan.",
        "cta_kw": "SIGNAGE",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#Wayfinding", "#SignSystem", "#HospitalityBranding", "#SpatialDesign", "#PortfolioWTK"],
    },
    "hm-sampoerna-corporate-ramadan-gathering": {
        "hook_id": "Tata visual panggung ballroom yang hangat dan formal untuk agenda silaturahmi media korporasi.",
        "brief_id": "WTK menyiapkan desain backdrop panggung ballroom skala besar serta arahan visual acara Buka Puasa Bersama Media PT HM Sampoerna Tbk. di Jakarta lengkap hingga artwork siap produksi.",
        "cta_kw": "EVENT",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#BallroomStage", "#CorporateEvent", "#EventDesign", "#VisualDirection", "#PortfolioWTK"],
    },
    "pt-yasunli-palm-hill-golf-cart-branding": {
        "hook_id": "Penempatan brand industri di ruang out-of-home strategis lewat livery armada golf cart.",
        "brief_id": "PT Warna Timur Kreasindo menangani desain stiker kaca armada 80×20 cm, penempatan media luar ruang, hingga supervisi cetak dan pemasangan untuk branding golf cart PT Yasunli Abadi Utama Plastik di Palm Hill Golf Club Sentul.",
        "cta_kw": "BRANDING",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#FleetBranding", "#OOHAdvertising", "#BrandPlacement", "#IndustrialMarketing", "#PortfolioWTK"],
    },
    "sumbawa-timur-mining-world-environment-day-2022": {
        "hook_id": "Kampanye keberlanjutan #OnlyOneEarth yang diterjemahkan ke plakat akrilik, apparel, dan tumbler ramah lingkungan.",
        "brief_id": "Untuk peringatan World Environment Day 2022 PT Sumbawa Timur Mining, WTK merancang identitas visual ESG, plakat penghargaan akrilik melingkar, kaos kampanye, serta tumbler metalik kustom dalam tiga pilihan warna.",
        "cta_kw": "MERCH",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#ESGDesign", "#WorldEnvironmentDay", "#CorporateMerchandise", "#AwardPlaque", "#PortfolioWTK"],
    },
    "pt-sumbawa-timur-mining-corporate-identity": {
        "hook_id": "Implementasi identitas brand terpadu 'Copper Powers Progress' lintas cetak, digital, seragam, hingga armada lapangan.",
        "brief_id": "PT Warna Timur Kreasindo mengembangkan sistem identitas menyeluruh bagi PT Sumbawa Timur Mining (STM)—mencakup stationery eksekutif, sistem UI website, majalah editorial Bune Haba, visual media sosial, seragam & helm safety lapangan, hingga branding kendaraan operasional.",
        "cta_kw": "BRAND",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#BrandIdentity", "#CorporateBranding", "#MiningIndustry", "#EditorialMagazine", "#PortfolioWTK"],
    },
    "pt-sumbawa-timur-geothermal-corporate-identity": {
        "hook_id": "Identitas energi bersih 'Nature Energizing Progress' yang menyatu di kantor, platform digital, hingga site operasional.",
        "brief_id": "Untuk PT Sumbawa Timur Geothermal (STG), WTK menyusun sistem identitas korporasi end-to-end meliputi stationery, website & media sosial, seragam lapangan, rompi & helm HSE, livery kendaraan site, serta merchandise korporasi.",
        "cta_kw": "BRAND",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#CleanEnergyBranding", "#CorporateIdentity", "#GeothermalIndonesia", "#HSEBranding", "#PortfolioWTK"],
    },
    "vale-base-metals-exhibition-booth-2025": {
        "hook_id": "Paviliun pameran arsitektural yang memadukan dinding display mineral, taman vertikal biofilik, dan lounge konsultasi.",
        "brief_id": "PT Warna Timur Kreasindo merancang desain 3D exhibition booth Vale Base Metals ('Providing Mineral Security') 2025—menghadirkan dinding display melengkung, taman vertikal hijau, grafis ruang, serta area lounge konsultasi VIP.",
        "cta_kw": "BOOTH",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#ExhibitionBooth", "#3DBoothDesign", "#BiophilicDesign", "#MiningExhibition", "#PortfolioWTK"],
    },
    "mining-exploration-field-photography": {
        "hook_id": "Fotografi dokumenter lapangan yang menangkap presisi eksplorasi geologi, logistik helikopter, dan tim HSE.",
        "brief_id": "Tim produksi WTK melakukan peliputan fotografi industrial langsung di lokasi eksplorasi pertambangan—mendokumentasikan operasi helikopter, safety briefing, kru pengeboran, potret geolog, hingga gudang core logging untuk perpustakaan foto korporasi.",
        "cta_kw": "FOTO",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#IndustrialPhotography", "#MiningPhotography", "#CorporateDocumentary", "#FieldProduction", "#PortfolioWTK"],
    },
    "industrial-fabrication-engineering-photography": {
        "hook_id": "Menangkap ketangguhan rekayasa baja, percikan pengelasan, dan keahlian tim teknik dengan standar editorial.",
        "brief_id": "Untuk HBSM Industrial Engineering, WTK memproduksi seri fotografi workshop fabrikasi, pengelasan presisi, perbaikan pompa industri, potret editorial tim engineering, hingga dokumentasi kolaborasi kantor.",
        "cta_kw": "FOTO",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#IndustrialPhotography", "#Fabrication", "#EngineeringPhotography", "#CompanyProfilePhoto", "#PortfolioWTK"],
    },
    "commercial-product-studio-photography": {
        "hook_id": "Packshot komersial bersih dengan akurasi warna dan tekstur untuk mengangkat kelas produk kecantikan & skincare.",
        "brief_id": "PT Warna Timur Kreasindo mengarahkan pemotretan studio produk skincare dan kecantikan dengan pencahayaan presisi serta retouching akurat warna—siap untuk e-commerce, katalog ritel, dan kampanye iklan digital.",
        "cta_kw": "FOTO",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#ProductPhotography", "#SkincarePhotography", "#CommercialStudio", "#Packshot", "#PortfolioWTK"],
    },
    "koni-kota-bogor-indoor-action-film": {
        "hook_id": "Film aksi olahraga berkonsep pencahayaan dramatis yang menangkap disiplin dan energi atlet KONI Kota Bogor.",
        "brief_id": "PT Warna Timur Kreasindo memproduksi film aksi berdurasi 60 detik untuk KONI Kota Bogor dengan sinematografi kontras tinggi, ritme penyuntingan cepat, color grading sinematik, dan desain suara perkusif untuk kanal resmi maupun layar arena.",
        "cta_kw": "VIDEO",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#VideoProduction", "#SportFilm", "#Cinematography", "#KONIKotaBogor", "#PortfolioWTK"],
    },
    "birdie-brand-commercial-film": {
        "hook_id": "Film komersial modern yang menerjemahkan karakter apparel dan gaya hidup golf Birdie ke dalam gerak sinematik.",
        "brief_id": "WTK memproduksi film komersial resmi Birdie dengan arahan visual gaya hidup golf kontemporer, detail material produk, dan color grading editorial yang selaras dengan materi pameran serta lookbook cetak Birdie.",
        "cta_kw": "VIDEO",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#BrandFilm", "#CommercialVideo", "#VideoProduction", "#GolfLifestyle", "#PortfolioWTK"],
    },
    "elti-gramedia-english-curriculum-books": {
        "hook_id": "Satu arsitektur penerbitan yang menyatukan 49 jilid buku kurikulum bahasa Inggris dari TK hingga TOEFL®.",
        "brief_id": "Untuk ELTI Gramedia, PT Warna Timur Kreasindo merancang sistem sampul 49 volume, kode warna & punggung buku 7 jenjang, ilustrasi karakter & landmark kustom, tata letak isi akademik, hingga persiapan pracetak siap naik mesin.",
        "cta_kw": "EDITORIAL",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#BookDesign", "#EditorialIllustration", "#PublishingSystem", "#ELTIGramedia", "#PortfolioWTK"],
    },
    "stm-stg-cultural-heritage-desk-calendar-2027": {
        "hook_id": "Merayakan warisan budaya Dompu lewat 12 ilustrasi cukil kayu indigo-emas dalam kalender meja korporasi 2027.",
        "brief_id": "PT Warna Timur Kreasindo merancang Kalender Meja Spiral A5 (26 halaman) 2027 untuk PT Sumbawa Timur Mining & PT Sumbawa Timur Geothermal bertema 'Khazanah Bumi Nggahi Rawi Pahu'—lengkap dengan 12 ilustrasi budaya kustom, narasi dwibahasa, dan spesifikasi pracetak.",
        "cta_kw": "EDITORIAL",
        "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#CorporateCalendar", "#CulturalIllustration", "#EditorialDesign", "#DompuHeritage", "#PortfolioWTK"],
    },
}


def _uri(path: Path) -> str:
    mime, _ = mimetypes.guess_type(str(path))
    return f"data:{mime or 'application/octet-stream'};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def _fonts_css() -> str:
    rows = [
        ("Plus Jakarta Sans", FONTS_DIR / "PlusJakartaSans.ttf", "200 800", "normal"),
        ("Instrument Serif", FONTS_DIR / "InstrumentSerif-Regular.ttf", "400", "normal"),
        ("Instrument Serif", FONTS_DIR / "InstrumentSerif-Italic.ttf", "400", "italic"),
        ("IBM Plex Mono", FONTS_DIR / "IBMPlexMono-Regular.ttf", "400", "normal"),
        ("IBM Plex Mono", FONTS_DIR / "IBMPlexMono-Medium.ttf", "500", "normal"),
    ]
    return "\n".join(
        f"@font-face{{font-family:'{f}';src:url('{_uri(p)}') format('truetype');font-weight:{w};font-style:{s};font-display:block;}}"
        for f, p, w, s in rows
        if p.is_file()
    )


def _theme_tokens(dark: bool) -> dict[str, str]:
    if dark:
        return {
            "bg": "#0E0E0D",
            "surface": "#181816",
            "surface2": "rgba(255,255,255,0.05)",
            "ink": "#F5F4F0",
            "muted": "rgba(245,244,240,0.72)",
            "subtle": "rgba(245,244,240,0.48)",
            "border": "rgba(255,255,255,0.14)",
            "frame_border": "rgba(255,255,255,0.18)",
            "pill_bg": "rgba(255,255,255,0.07)",
            "pill_ink": "#F5F4F0",
            "accent": "#F4D414",
            "accent_kicker": "#2EB0E0",
            "cta_bg": "#F4D414",
            "cta_ink": "#0E0E0D",
            "cta_circle_bg": "#0E0E0D",
            "cta_circle_ink": "#F4D414",
            "dot_off": "rgba(255,255,255,0.24)",
            "dot_on": "#F4D414",
            "grid_line": "rgba(255,255,255,0.045)",
            "glow": (
                "radial-gradient(circle at 86% 14%, rgba(46,176,224,0.16) 0%, transparent 42%),"
                "radial-gradient(circle at 12% 88%, rgba(216,56,50,0.12) 0%, transparent 44%)"
            ),
        }
    return {
        "bg": "#F7F6F3",
        "surface": "#EFECE6",
        "surface2": "#FFFFFF",
        "ink": "#111111",
        "muted": "#4B4B47",
        "subtle": "#787872",
        "border": "#DDD9CF",
        "frame_border": "rgba(17,17,17,0.14)",
        "pill_bg": "rgba(17,17,17,0.05)",
        "pill_ink": "#111111",
        "accent": "#D83832",
        "accent_kicker": "#D83832",
        "cta_bg": "#111111",
        "cta_ink": "#FFFFFF",
        "cta_circle_bg": "#F4D414",
        "cta_circle_ink": "#111111",
        "dot_off": "rgba(17,17,17,0.20)",
        "dot_on": "#111111",
        "grid_line": "rgba(17,17,17,0.045)",
        "glow": (
            "radial-gradient(circle at 88% 12%, rgba(244,212,20,0.14) 0%, transparent 42%),"
            "radial-gradient(circle at 10% 88%, rgba(46,176,224,0.10) 0%, transparent 42%)"
        ),
    }


def _dots(active: int, total: int, t: dict[str, str]) -> str:
    spans = []
    for i in range(1, total + 1):
        if i == active:
            spans.append(f'<span style="height:8px;width:28px;border-radius:999px;background:{t["dot_on"]}"></span>')
        else:
            spans.append(f'<span style="height:8px;width:8px;border-radius:999px;background:{t["dot_off"]}"></span>')
    return f'<div style="display:flex;align-items:center;gap:8px">{"".join(spans)}</div>'


def _common_head(w: int, h: int, fonts_css: str, t: dict[str, str]) -> str:
    return f"""<!DOCTYPE html><html lang="id"><head><meta charset="utf-8"/><style>
{fonts_css}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{w}px;height:{h}px;overflow:hidden;font-family:'Plus Jakarta Sans',sans-serif;background:{t['bg']};color:{t['ink']};-webkit-font-smoothing:antialiased}}
.stage{{position:relative;width:{w}px;height:{h}px;overflow:hidden;background:{t['bg']};background-image:{t['glow']}}}
.spec{{position:absolute;top:0;left:0;right:0;height:6px;background:linear-gradient(90deg,#2EB0E0 0%,#D83832 50%,#F4D414 100%);z-index:20}}
.grid{{position:absolute;inset:0;pointer-events:none;background-image:linear-gradient({t['grid_line']} 1px,transparent 1px),linear-gradient(90deg,{t['grid_line']} 1px,transparent 1px);background-size:72px 72px}}
.wrap{{position:relative;z-index:5;width:100%;height:100%;padding:52px 68px 52px 68px;display:flex;flex-direction:column;justify-content:space-between}}
.top{{display:flex;align-items:center;justify-content:space-between}}
.logo{{height:54px;width:auto}}
.pill-top{{font-family:'IBM Plex Mono',monospace;font-size:13px;font-weight:500;letter-spacing:0.12em;color:{t['pill_ink']};background:{t['pill_bg']};border:1px solid {t['border']};padding:8px 16px;border-radius:999px;text-transform:uppercase}}
.photo-box{{width:944px;height:531px;border-radius:16px;overflow:hidden;border:1.5px solid {t['frame_border']};background:#111111;position:relative;box-shadow:0 22px 46px rgba(0,0,0,0.16)}}
.photo-box img{{width:100%;height:100%;object-fit:contain;background:#0E0E0D;display:block}}
.photo-box.cover-16x9 img{{object-fit:cover}}
.photo-tag{{position:absolute;left:16px;top:16px;font-family:'IBM Plex Mono',monospace;font-size:12px;font-weight:500;letter-spacing:0.10em;color:#FFFFFF;background:rgba(14,14,13,0.78);backdrop-filter:blur(8px);border:1px solid rgba(255,255,255,0.22);padding:6px 13px;border-radius:999px;text-transform:uppercase}}
.kicker{{display:inline-flex;align-items:center;gap:10px;font-family:'IBM Plex Mono',monospace;font-size:13.5px;font-weight:500;letter-spacing:0.13em;color:{t['accent_kicker']};text-transform:uppercase}}
.kdot{{width:8px;height:8px;border-radius:50%;background:{t['accent_kicker']}}}
.title{{font-size:48px;line-height:1.05;font-weight:800;letter-spacing:-0.036em;color:{t['ink']}}}
.summary{{font-size:21.5px;line-height:1.45;color:{t['muted']};font-weight:400}}
.chips{{display:flex;flex-wrap:wrap;gap:9px}}
.chip{{font-family:'IBM Plex Mono',monospace;font-size:12px;letter-spacing:0.06em;color:{t['ink']};background:{t['surface2']};border:1px solid {t['border']};padding:7px 13px;border-radius:999px}}
.foot{{display:flex;align-items:center;justify-content:space-between;padding-top:16px;border-top:1px solid {t['border']}}}
.cta{{display:inline-flex;align-items:center;gap:14px;background:{t['cta_bg']};color:{t['cta_ink']};padding:12px 20px 12px 20px;border-radius:999px;font-size:17px;font-weight:800}}
.cta-c{{width:32px;height:32px;border-radius:50%;background:{t['cta_circle_bg']};color:{t['cta_circle_ink']};display:flex;align-items:center;justify-content:center;font-size:17px;font-weight:800}}
.handle{{font-family:'IBM Plex Mono',monospace;font-size:13px;letter-spacing:0.10em;color:{t['subtle']}}}
</style></head><body>"""


def _build_carousel_cover(
    proj: dict[str, Any],
    idx: int,
    total_projects: int,
    total_slides: int,
    cover_uri: str,
    logo_uri: str,
    fonts_css: str,
    dark: bool,
    hook_id: str,
) -> str:
    t = _theme_tokens(dark)
    e = html.escape
    title = e(proj["title"])
    client = e(proj["clientName"])
    cat = e(proj["category"])
    year = e(str(proj.get("year", "WTK Archive")))
    sector = e(proj.get("sector", ""))
    chips = "".join(f'<span class="chip">{e(d)}</span>' for d in proj.get("deliverables", [])[:3])
    title_size = "42px" if len(proj["title"]) > 56 else ("46px" if len(proj["title"]) > 40 else "52px")
    return f"""{_common_head(1080, 1350, fonts_css, t)}
<div class="stage"><div class="spec"></div><div class="grid"></div>
<div class="wrap">
  <header class="top">
    <img class="logo" src="{logo_uri}"/>
    <div class="pill-top">PORTFOLIO {idx:02d} / {total_projects:02d} · {cat}</div>
  </header>

  <div class="photo-box cover-16x9">
    <img src="{cover_uri}"/>
    <div class="photo-tag">{year} · {sector}</div>
  </div>

  <section style="display:flex;flex-direction:column;gap:16px">
    <div class="kicker"><span class="kdot"></span><span>CLIENT · {client}</span></div>
    <h1 class="title" style="font-size:{title_size}">{title}</h1>
    <p class="summary">{e(hook_id)}</p>
    <div class="chips">{chips}</div>
  </section>

  <footer class="foot">
    <div class="cta"><span>Geser lihat detail proyek</span><span class="cta-c">→</span></div>
    {_dots(1, total_slides, t)}
  </footer>
</div></div></body></html>"""


def _build_carousel_plate_single(
    proj: dict[str, Any],
    slide_no: int,
    total_slides: int,
    plate_idx: int,
    img_uri: str,
    plate_caption: str,
    pillar_title: str,
    pillar_detail: str,
    logo_uri: str,
    fonts_css: str,
    dark: bool,
) -> str:
    t = _theme_tokens(dark)
    e = html.escape
    client = e(proj["clientName"])
    cat = e(proj["category"])
    return f"""{_common_head(1080, 1350, fonts_css, t)}
<div class="stage"><div class="spec"></div><div class="grid"></div>
<div class="wrap">
  <header class="top">
    <img class="logo" src="{logo_uri}"/>
    <div class="pill-top">{slide_no:02d} / {total_slides:02d} · {cat}</div>
  </header>

  <div style="display:flex;flex-direction:column;gap:24px">
    <div style="display:flex;align-items:flex-end;justify-content:space-between;gap:20px">
      <div style="display:flex;flex-direction:column;gap:8px">
        <div class="kicker"><span class="kdot"></span><span>{client} · PLATE {plate_idx:02d}</span></div>
        <h2 style="font-size:38px;line-height:1.08;font-weight:800;letter-spacing:-0.03em;color:{t['ink']}">{e(plate_caption)}</h2>
      </div>
      <div style="font-family:'Instrument Serif',serif;font-style:italic;font-size:66px;line-height:0.8;color:{t['accent']}">{plate_idx:02d}</div>
    </div>

    <div class="photo-box">
      <img src="{img_uri}"/>
    </div>

    <div style="background:{t['surface']};border:1px solid {t['border']};border-left:4px solid #2EB0E0;border-radius:0 16px 16px 0;padding:22px 26px;display:flex;flex-direction:column;gap:6px">
      <div style="font-family:'IBM Plex Mono',monospace;font-size:12.5px;letter-spacing:0.12em;color:{t['accent_kicker']};text-transform:uppercase">{e(pillar_title)}</div>
      <div style="font-size:20px;line-height:1.45;color:{t['muted']}">{e(pillar_detail)}</div>
    </div>
  </div>

  <footer class="foot">
    <div class="handle">WEBSITE WTK PORTFOLIO · @WARNATIMURKREASINDO</div>
    {_dots(slide_no, total_slides, t)}
  </footer>
</div></div></body></html>"""


def _build_carousel_plate_diptych(
    proj: dict[str, Any],
    slide_no: int,
    total_slides: int,
    plates: list[tuple[int, str, str]],
    logo_uri: str,
    fonts_css: str,
    dark: bool,
) -> str:
    t = _theme_tokens(dark)
    e = html.escape
    client = e(proj["clientName"])
    cat = e(proj["category"])
    cards = []
    for pno, uri, cap in plates:
        cards.append(
            f"""<div style="display:flex;flex-direction:column;gap:10px;align-items:center">
              <div style="width:768px;height:432px;border-radius:14px;overflow:hidden;border:1.5px solid {t['frame_border']};background:#0E0E0D;box-shadow:0 18px 36px rgba(0,0,0,0.16)">
                <img src="{uri}" style="width:100%;height:100%;object-fit:contain;display:block"/>
              </div>
              <div style="width:768px;display:flex;align-items:center;justify-content:space-between;font-family:'IBM Plex Mono',monospace;font-size:13px;color:{t['muted']}">
                <span style="color:{t['accent_kicker']};font-weight:600">PLATE {pno:02d}</span>
                <span style="text-align:right">{e(cap)}</span>
              </div>
            </div>"""
        )
    return f"""{_common_head(1080, 1350, fonts_css, t)}
<div class="stage"><div class="spec"></div><div class="grid"></div>
<div class="wrap">
  <header class="top">
    <img class="logo" src="{logo_uri}"/>
    <div class="pill-top">{slide_no:02d} / {total_slides:02d} · {cat}</div>
  </header>

  <div style="display:flex;flex-direction:column;gap:22px;align-items:center">
    <div style="width:100%;display:flex;align-items:center;justify-content:space-between">
      <div class="kicker"><span class="kdot"></span><span>{client} · GALLERY SHOWCASE</span></div>
      <div class="handle">ZERO-CROP 16:9 PLATES</div>
    </div>
    {"".join(cards)}
  </div>

  <footer class="foot">
    <div class="handle">WEBSITE WTK PORTFOLIO · @WARNATIMURKREASINDO</div>
    {_dots(slide_no, total_slides, t)}
  </footer>
</div></div></body></html>"""


def _build_carousel_closing(
    proj: dict[str, Any],
    idx: int,
    total_projects: int,
    total_slides: int,
    cover_uri: str,
    logo_uri: str,
    fonts_css: str,
    dark: bool,
    brief_id: str,
    cta_kw: str,
) -> str:
    t = _theme_tokens(dark)
    e = html.escape
    client = e(proj["clientName"])
    title = e(proj["title"])
    slug = e(proj["slug"])
    year = e(str(proj.get("year", "WTK Archive")))
    cat = e(proj["category"])
    deliv_html = "".join(f'<span class="chip">{e(d)}</span>' for d in proj.get("deliverables", []))
    return f"""{_common_head(1080, 1350, fonts_css, t)}
<div class="stage"><div class="spec"></div><div class="grid"></div>
<div class="wrap">
  <header class="top">
    <img class="logo" src="{logo_uri}"/>
    <div class="pill-top">{total_slides:02d} / {total_slides:02d} · CASE STUDY BRIEF</div>
  </header>

  <section style="display:flex;flex-direction:column;gap:26px">
    <div style="display:grid;grid-template-columns:1fr 270px;gap:24px;align-items:center">
      <div style="display:flex;flex-direction:column;gap:12px">
        <div class="kicker"><span class="kdot"></span><span>PORTFOLIO #{idx:02d} · {year}</span></div>
        <h2 style="font-size:44px;line-height:1.05;font-weight:800;letter-spacing:-0.036em;color:{t['ink']}">{title}</h2>
        <div style="font-family:'IBM Plex Mono',monospace;font-size:13.5px;color:{t['subtle']}">{client} · {cat}</div>
      </div>
      <div style="width:270px;height:152px;border-radius:14px;overflow:hidden;border:1.5px solid {t['frame_border']};background:#0E0E0D;box-shadow:0 16px 34px rgba(0,0,0,0.2)">
        <img src="{cover_uri}" style="width:100%;height:100%;object-fit:cover;display:block"/>
      </div>
    </div>

    <div style="background:{t['surface']};border:1px solid {t['border']};border-radius:20px;padding:26px 28px;display:flex;flex-direction:column;gap:14px">
      <div style="font-family:'IBM Plex Mono',monospace;font-size:13px;font-weight:600;letter-spacing:0.13em;color:{t['accent_kicker']}">RINGKASAN PEKERJAAN WTK</div>
      <p style="font-size:21.5px;line-height:1.48;color:{t['ink']}">{e(brief_id)}</p>
    </div>

    <div style="display:flex;flex-direction:column;gap:12px">
      <div style="font-family:'IBM Plex Mono',monospace;font-size:13px;font-weight:600;letter-spacing:0.13em;color:{t['subtle']}">RUANG LINGKUP &amp; DELIVERABLES</div>
      <div class="chips">{deliv_html}</div>
    </div>

    <div style="background:{'linear-gradient(135deg,rgba(244,212,20,0.14),rgba(46,176,224,0.10))' if dark else '#111111'};border:1.5px solid {'rgba(244,212,20,0.45)' if dark else '#111111'};border-radius:22px;padding:24px 28px;display:flex;align-items:center;justify-content:space-between;gap:20px">
      <div style="display:flex;flex-direction:column;gap:6px">
        <div style="font-size:22px;font-weight:800;color:#FFFFFF;letter-spacing:-0.02em">Lihat studi kasus lengkap di Website WTK</div>
        <div style="font-family:'IBM Plex Mono',monospace;font-size:13.5px;color:rgba(255,255,255,0.78)">website-wtk.vercel.app/work/{slug}</div>
      </div>
      <div style="display:inline-flex;align-items:center;gap:12px;background:#F4D414;color:#111111;padding:13px 20px;border-radius:999px;font-size:16.5px;font-weight:800;white-space:nowrap">
        <span>DM "{e(cta_kw)}"</span><span>→</span>
      </div>
    </div>
  </section>

  <footer class="foot">
    <div class="handle">@WARNATIMURKREASINDO · PT WARNA TIMUR KREASINDO</div>
    {_dots(total_slides, total_slides, t)}
  </footer>
</div></div></body></html>"""


def _build_single_feed_portrait(
    proj: dict[str, Any],
    idx: int,
    total_projects: int,
    cover_uri: str,
    logo_uri: str,
    fonts_css: str,
    dark: bool,
    hook_id: str,
    cta_kw: str,
) -> str:
    t = _theme_tokens(dark)
    e = html.escape
    title = e(proj["title"])
    client = e(proj["clientName"])
    cat = e(proj["category"])
    year = e(str(proj.get("year", "WTK Archive")))
    sector = e(proj.get("sector", ""))
    slug = e(proj["slug"])
    deliv_html = "".join(f'<span class="chip">{e(d)}</span>' for d in proj.get("deliverables", [])[:4])
    title_size = "40px" if len(proj["title"]) > 56 else ("44px" if len(proj["title"]) > 40 else "48px")
    return f"""{_common_head(1080, 1350, fonts_css, t)}
<div class="stage"><div class="spec"></div><div class="grid"></div>
<div class="wrap">
  <header class="top">
    <img class="logo" src="{logo_uri}"/>
    <div class="pill-top">PORTFOLIO {idx:02d} / {total_projects:02d} · {cat}</div>
  </header>

  <div class="photo-box cover-16x9">
    <img src="{cover_uri}"/>
    <div class="photo-tag">{year} · {sector}</div>
  </div>

  <section style="display:flex;flex-direction:column;gap:16px">
    <div class="kicker"><span class="kdot"></span><span>CLIENT · {client}</span></div>
    <h1 class="title" style="font-size:{title_size}">{title}</h1>
    <p class="summary">{e(hook_id)}</p>
    <div class="chips">{deliv_html}</div>
  </section>

  <footer class="foot">
    <div class="cta"><span>DM "{e(cta_kw)}" · Diskusi Proyek</span><span class="cta-c">→</span></div>
    <div style="text-align:right">
      <div class="handle" style="color:{t['ink']};font-weight:600">@WARNATIMURKREASINDO</div>
      <div class="handle" style="font-size:11.5px">website-wtk.vercel.app/work/{slug}</div>
    </div>
  </footer>
</div></div></body></html>"""


def _build_cinema_square_feed(
    proj: dict[str, Any],
    idx: int,
    total_projects: int,
    cover_uri: str,
    logo_uri: str,
    fonts_css: str,
    hook_id: str,
    cta_kw: str,
) -> str:
    t = _theme_tokens(dark=True)
    e = html.escape
    title = e(proj["title"])
    client = e(proj["clientName"])
    year = e(str(proj.get("year", "2024")))
    slug = e(proj["slug"])
    deliv_html = "".join(f'<span class="chip">{e(d)}</span>' for d in proj.get("deliverables", [])[:4])
    return f"""{_common_head(1080, 1080, fonts_css, t)}
<div class="stage"><div class="spec"></div><div class="grid"></div>
<div class="wrap" style="padding:44px 60px 44px 60px">
  <header class="top">
    <img class="logo" style="height:48px" src="{logo_uri}"/>
    <div class="pill-top">PORTFOLIO {idx:02d} / {total_projects:02d} · VIDEOGRAPHY · {year}</div>
  </header>

  <div style="position:relative;width:960px;height:540px;border-radius:16px;overflow:hidden;border:1.5px solid rgba(255,255,255,0.22);background:#000;box-shadow:0 24px 48px rgba(0,0,0,0.45)">
    <img src="{cover_uri}" style="width:100%;height:100%;object-fit:cover;display:block"/>
    <div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(14,14,13,0.34) 0%,transparent 30%,transparent 65%,rgba(14,14,13,0.65) 100%)"></div>
    <div style="position:absolute;top:16px;left:18px;display:inline-flex;align-items:center;gap:8px;font-family:'IBM Plex Mono',monospace;font-size:12px;font-weight:600;letter-spacing:0.12em;color:#FFFFFF;background:rgba(14,14,13,0.72);border:1px solid rgba(255,255,255,0.22);padding:6px 13px;border-radius:999px">
      <span style="width:8px;height:8px;border-radius:50%;background:#D83832;box-shadow:0 0 10px #D83832"></span>
      <span>FILM SHOWCASE · 16:9 MASTER</span>
    </div>
    <div style="position:absolute;bottom:16px;right:18px;display:inline-flex;align-items:center;gap:10px;background:#F4D414;color:#0E0E0D;padding:9px 16px;border-radius:999px;font-family:'IBM Plex Mono',monospace;font-size:12.5px;font-weight:700;letter-spacing:0.06em">
      <span>▶ TONTON DI WEBSITE WTK</span>
    </div>
  </div>

  <section style="display:flex;flex-direction:column;gap:12px">
    <div class="kicker"><span class="kdot"></span><span>CLIENT · {client}</span></div>
    <h1 class="title" style="font-size:38px;line-height:1.06">{title}</h1>
    <p class="summary" style="font-size:19px;line-height:1.4">{e(hook_id)}</p>
    <div class="chips">{deliv_html}</div>
  </section>

  <footer class="foot" style="padding-top:12px">
    <div class="cta" style="padding:10px 18px;font-size:15.5px"><span>DM "{e(cta_kw)}" · Produksi Film</span><span class="cta-c" style="width:28px;height:28px;font-size:15px">→</span></div>
    <div style="text-align:right">
      <div class="handle" style="color:#F5F4F0;font-weight:600">@WARNATIMURKREASINDO</div>
      <div class="handle" style="font-size:11px">website-wtk.vercel.app/work/{slug}</div>
    </div>
  </footer>
</div></div></body></html>"""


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
    video_line_id = f"\nTonton film lengkapnya di YouTube: {video_urls[0]}" if video_urls else ""
    video_line_en = f"\nWatch the full film: {video_urls[0]}" if video_urls else ""

    swipe_line = "\n\nGeser slide di atas untuk melihat rangkaian hasil pengerjaan aslinya." if fmt == "carousel" else ""
    caption_id = (
        f"[PORTFOLIO WTK #{idx:02d}] {title}\n\n"
        f"{copy_meta['brief_id']}{swipe_line}\n\n"
        f"Ruang lingkup pengerjaan:\n{deliv_lines}\n\n"
        f"Lihat studi kasus & galeri lengkapnya di website resmi WTK:\n{website_url}{video_line_id}\n\n"
        f"Sedang merencanakan proyek {cat.lower()} untuk perusahaan atau brand Anda? "
        f"Kirim DM \"{copy_meta['cta_kw']}\" ke @warnatimurkreasindo untuk diskusi konsep bersama tim PT Warna Timur Kreasindo."
    )
    caption_en = (
        f"{title} — {proj['summary']} "
        f"Explore the full case study on our official website: {website_url}{video_line_en} "
        f"DM \"{copy_meta['cta_kw']}\" to @warnatimurkreasindo to start a conversation."
    )
    hashtags = " ".join(copy_meta["tags"])
    urls_block = "\n".join(f"Slide {i:02d}: {u}" for i, u in enumerate(slide_urls, 1)) if len(slide_urls) > 1 else f"Feed Image: {slide_urls[0]}"
    ready_txt = (
        f"====================================================================\n"
        f"PT WARNA TIMUR KREASINDO (@warnatimurkreasindo)\n"
        f"WEBSITE WTK 1 PORTFOLIO SOCIAL PACK — PROYEK #{idx:02d} / 28\n"
        f"====================================================================\n"
        f"Judul Proyek : {title}\n"
        f"Klien        : {client}\n"
        f"Kategori     : {cat} ({year})\n"
        f"Format IG    : {fmt.upper()} ({len(slide_urls)} slide · {dims} sRGB JPEG)\n"
        f"Website WTK  : {website_url}\n"
        f"Status       : review (AUTO_PUBLISH=false · Manual Posting)\n\n"
        f"LINK DOWNLOAD HP (RAW GITHUB HTTPS):\n{urls_block}\n\n"
        f"--------------------------------------------------------------------\n"
        f"CAPTION INDONESIA (SIAP COPY-PASTE)\n"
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
    projects: list[dict[str, Any]] = sorted(
        [p for p in cms["projects"] if p.get("status", "published") == "published"],
        key=lambda x: int(x.get("sortOrder") or x.get("indexCode") or 0),
    )
    total_projects = len(projects)
    fonts_css = _fonts_css()
    logo_light_uri = _uri(LOGO_LIGHT)
    logo_dark_uri = _uri(LOGO_DARK)

    content_root = PORTFOLIO_REPO / "content"
    catalog_path = PORTFOLIO_REPO / "catalog/wtk_portfolio_social_catalog.json"
    content_root.mkdir(parents=True, exist_ok=True)
    catalog_path.parent.mkdir(parents=True, exist_ok=True)

    chrome_path = shutil.which("google-chrome") or "/usr/bin/google-chrome"
    catalog_items: list[dict[str, Any]] = []
    total_rendered_images = 0

    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=chrome_path,
            headless=True,
            args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"],
        )
        page_45 = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
        page_11 = browser.new_page(viewport={"width": 1080, "height": 1080}, device_scale_factor=2)

        def render_to_jpg(html_str: str, out_jpg: Path, square: bool = False) -> None:
            pg = page_11 if square else page_45
            size = (1080, 1080) if square else (1080, 1350)
            pg.set_content(html_str, wait_until="load")
            pg.evaluate("() => document.fonts.ready")
            png_bytes = pg.screenshot(type="png")
            with Image.open(io.BytesIO(png_bytes)) as im:
                rgb = im.convert("RGB").resize(size, Image.Resampling.LANCZOS)
                out_jpg.parent.mkdir(parents=True, exist_ok=True)
                rgb.save(out_jpg, format="JPEG", quality=94, subsampling=0, optimize=True)

        for idx, proj in enumerate(projects, 1):
            slug = proj["slug"]
            folder_name = f"{idx:02d}_{slug}"
            proj_dir = content_root / folder_name
            proj_dir.mkdir(parents=True, exist_ok=True)

            # Gather unique existing real images (cover first, then gallery)
            raw_imgs: list[tuple[str, str]] = []
            cover_src = proj.get("coverImageUrl") or ""
            if cover_src:
                raw_imgs.append((cover_src, proj.get("coverAlt") or proj["title"]))
            for g in proj.get("gallery", []):
                src = g.get("src") if isinstance(g, dict) else g
                cap = g.get("caption") or g.get("alt") or proj["title"] if isinstance(g, dict) else proj["title"]
                if src and all(src != x[0] for x in raw_imgs):
                    raw_imgs.append((src, cap))

            valid_imgs: list[tuple[Path, str]] = []
            for src, cap in raw_imgs:
                fp = WEBSITE_REPO / "public" / src.lstrip("/")
                if fp.is_file():
                    valid_imgs.append((fp, cap))

            copy_meta = ID_COPY.get(
                slug,
                {
                    "hook_id": proj["summary"],
                    "brief_id": proj.get("overview") or proj["summary"],
                    "cta_kw": "WTK",
                    "tags": ["#WarnaTimurKreasindo", "#CreativeInnovationSpace", "#PortfolioWTK"],
                },
            )
            dark = (idx % 2 == 0)
            logo_uri = logo_dark_uri if dark else logo_light_uri
            cover_uri = _uri(valid_imgs[0][0])

            is_video = proj.get("category") == "Videography"
            slide_files: list[str] = []

            if is_video:
                fmt = "feed_cinema_square"
                dims = "1080x1080"
                fname = f"wtk_{idx:02d}_{slug}_feed_1x1.jpg"
                html_str = _build_cinema_square_feed(
                    proj, idx, total_projects, cover_uri, logo_dark_uri, fonts_css, copy_meta["hook_id"], copy_meta["cta_kw"]
                )
                render_to_jpg(html_str, proj_dir / fname, square=True)
                slide_files.append(fname)
                dark = True
            elif len(valid_imgs) == 1:
                fmt = "feed_portrait"
                dims = "1080x1350"
                fname = f"wtk_{idx:02d}_{slug}_feed_4x5.jpg"
                html_str = _build_single_feed_portrait(
                    proj, idx, total_projects, cover_uri, logo_uri, fonts_css, dark, copy_meta["hook_id"], copy_meta["cta_kw"]
                )
                render_to_jpg(html_str, proj_dir / fname, square=False)
                slide_files.append(fname)
            else:
                fmt = "carousel"
                dims = "1080x1350"
                extra_imgs = valid_imgs[1:]
                # Pack gallery slides cleanly: 1 plate/slide if <= 3 extra images, else 2-up diptych slides
                plate_slides: list[list[tuple[int, Path, str]]] = []
                if len(extra_imgs) <= 3:
                    for p_i, (fp, cap) in enumerate(extra_imgs, 1):
                        plate_slides.append([(p_i, fp, cap)])
                else:
                    # Pair into 2-up diptychs (max 4 middle slides = max 6 total slides)
                    capped = extra_imgs[:8]
                    for j in range(0, len(capped), 2):
                        chunk = [(j + 1 + k, capped[j + k][0], capped[j + k][1]) for k in range(min(2, len(capped) - j))]
                        plate_slides.append(chunk)

                total_slides = 1 + len(plate_slides) + 1
                # Slide 1: Cover
                f1 = f"wtk_{idx:02d}_{slug}_slide_01.jpg"
                render_to_jpg(
                    _build_carousel_cover(
                        proj, idx, total_projects, total_slides, cover_uri, logo_uri, fonts_css, dark, copy_meta["hook_id"]
                    ),
                    proj_dir / f1,
                )
                slide_files.append(f1)

                # Middle slides: Gallery Plates
                pillars = (proj.get("visualExploration") or {}).get("pillars") or []
                for s_off, group in enumerate(plate_slides, 2):
                    fs = f"wtk_{idx:02d}_{slug}_slide_{s_off:02d}.jpg"
                    if len(group) == 1:
                        pno, fp, cap = group[0]
                        pil = pillars[(pno - 1) % len(pillars)] if pillars else {
                            "label": proj["category"],
                            "detail": copy_meta["brief_id"],
                        }
                        render_to_jpg(
                            _build_carousel_plate_single(
                                proj, s_off, total_slides, pno, _uri(fp), cap,
                                pil.get("label", proj["category"]), pil.get("detail", copy_meta["brief_id"]),
                                logo_uri, fonts_css, dark,
                            ),
                            proj_dir / fs,
                        )
                    else:
                        diptych_data = [(pno, _uri(fp), cap) for pno, fp, cap in group]
                        render_to_jpg(
                            _build_carousel_plate_diptych(
                                proj, s_off, total_slides, diptych_data, logo_uri, fonts_css, dark
                            ),
                            proj_dir / fs,
                        )
                    slide_files.append(fs)

                # Final slide: Case Study Brief & Website CTA
                f_last = f"wtk_{idx:02d}_{slug}_slide_{total_slides:02d}.jpg"
                render_to_jpg(
                    _build_carousel_closing(
                        proj, idx, total_projects, total_slides, cover_uri, logo_uri, fonts_css, dark,
                        copy_meta["brief_id"], copy_meta["cta_kw"],
                    ),
                    proj_dir / f_last,
                )
                slide_files.append(f_last)

            total_rendered_images += len(slide_files)
            slide_urls = [f"{RAW_BASE_URL}/content/{folder_name}/{fn}" for fn in slide_files]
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
                "theme": "dark" if dark else "light",
                "format": fmt,
                "dimensions": dims,
                "slide_count": len(slide_files),
                "source_image_count": len(valid_imgs),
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
            print(f"[{idx:02d}/{total_projects:02d}] {slug} -> {fmt} ({len(slide_files)}x {dims}, {'dark' if dark else 'light'})")

        browser.close()

    catalog = {
        "schema_version": 1,
        "source_website_repo": "HendroHermawan/Website-WTK",
        "portfolio_social_repo": "HendroHermawan/wtk-social-portfolio",
        "brand": "PT Warna Timur Kreasindo (@warnatimurkreasindo)",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "auto_publish": False,
        "total_projects": len(catalog_items),
        "total_rendered_images": total_rendered_images,
        "format_summary": {
            "carousel_4x5": sum(1 for x in catalog_items if x["format"] == "carousel"),
            "feed_portrait_4x5": sum(1 for x in catalog_items if x["format"] == "feed_portrait"),
            "feed_cinema_square_1x1": sum(1 for x in catalog_items if x["format"] == "feed_cinema_square"),
        },
        "projects": catalog_items,
    }
    catalog_path.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Build Master README.md inside wtk-social-portfolio
    rows_md = []
    for item in catalog_items:
        fmt_label = (
            f"Carousel ({item['slide_count']} slide · `1080×1350`)"
            if item["format"] == "carousel"
            else (
                "Single Feed (`1080×1080` Cinema)"
                if item["format"] == "feed_cinema_square"
                else "Single Feed (`1080×1350`)"
            )
        )
        cover_u = item["public_urls"][0]
        rows_md.append(
            f"| {item['index']:02d} | **{item['client']}** — {item['title']} | {item['category']} | {fmt_label} | {item['theme'].title()} | [Cover]({cover_u}) · [Folder]({item['folder']}/) · [Caption]({item['folder']}/READY_TO_COPY.txt) |"
        )
    readme = (
        "# PT Warna Timur Kreasindo — Website-to-Instagram Portfolio Content Studio\n\n"
        "Repositori konten media sosial **1-to-1** yang disinkronkan langsung dari portofolio resmi **[HendroHermawan/Website-WTK](https://github.com/HendroHermawan/Website-WTK)** "
        "(`1 Proyek = 1 Konten`) untuk akun **`@warnatimurkreasindo`** — sehingga feed Instagram WTK mewakili secara utuh seluruh karya nyata di website resmi WTK.\n\n"
        "## Ringkasan Produksi (100% Gratis · Rp 0 · `AUTO_PUBLISH=false`)\n"
        f"- **Total Proyek Portofolio:** `{len(catalog_items)} proyek` (100% dari `Website-WTK/data/cms-content.json`)\n"
        f"- **Total Aset Visual Ter-render:** `{total_rendered_images} gambar` (2× Retina sRGB JPEG, zero-crop 16:9 framing)\n"
        f"- **Carousel (`1080×1350` · 4:5 Portrait):** `{catalog['format_summary']['carousel_4x5']} proyek`\n"
        f"- **Single Feed Portrait (`1080×1350` · 4:5):** `{catalog['format_summary']['feed_portrait_4x5']} proyek`\n"
        f"- **Single Feed Cinema Square (`1080×1080` · 1:1):** `{catalog['format_summary']['feed_cinema_square_1x1']} proyek`\n"
        "- **Identitas Visual:** Alternating Website-WTK Light (`#F7F6F3`) & Deep Editorial Dark (`#0E0E0D`) + **WTK Set A** spectrum ribbon & logogram.\n\n"
        "## Daftar Lengkap 28 Konten Portofolio (1 Proyek = 1 Konten)\n\n"
        "| # | Proyek & Klien | Kategori | Format & Ukuran | Tema | Akses Cepat |\n"
        "| --- | --- | --- | --- | --- | --- |\n"
        + "\n".join(rows_md)
        + "\n\n## Cara Regenerasi Setelah Update Website-WTK\n"
        "```bash\n"
        "python3 scripts/build_portfolio_social_pack.py\n"
        "```\n"
    )
    (PORTFOLIO_REPO / "README.md").write_text(readme, encoding="utf-8")
    print(f"\nALL DONE: {len(catalog_items)} projects, {total_rendered_images} sRGB JPEG images rendered!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
