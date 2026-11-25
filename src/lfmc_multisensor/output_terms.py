"""Licence metadata shared by the GeoTIFF and NetCDF map writers."""

OUTPUT_TERMS_VERSION = "1.0"
OUTPUT_TERMS_EFFECTIVE_DATE = "2026-11-25"
OUTPUT_TERMS_URL = "https://github.com/valpamp/lfmc-multisensor/blob/output-terms-v1.0/OUTPUT_TERMS.md"

OUTPUT_COPYRIGHT = (
    "Copyright (c) 2026 Valerio Pampanoni, School of Aerospace Engineering, Sapienza University of Rome. "
    "Licensed under PolyForm Noncommercial 1.0.0 + Output Terms."
)
OUTPUT_TERMS_TAGS = {
    "OUTPUT_TERMS_VERSION": OUTPUT_TERMS_VERSION,
    "OUTPUT_TERMS_EFFECTIVE_DATE": OUTPUT_TERMS_EFFECTIVE_DATE,
    "OUTPUT_TERMS_URL": OUTPUT_TERMS_URL,
    "LICENSE": "PolyForm-Noncommercial-1.0.0 (software and models); LFMC Output Terms 1.0 (maps)",
    "USAGE_RESTRICTIONS": (
        "Free for noncommercial research, education and the own operations of public agencies and nonprofits. "
        "Commercial use, including paid contract work for government agencies, commercial archives and "
        "commercial data viewers, requires a separate written license. "
        "Contact: valerio.pampanoni@protonmail.com or valerio.pampanoni@uniroma1.it"
    ),
}


def output_policy_metadata():
    """Identify the output terms that apply to a newly written product."""
    return dict(version=OUTPUT_TERMS_VERSION, effective_date=OUTPUT_TERMS_EFFECTIVE_DATE,
                terms_url=OUTPUT_TERMS_URL, software_license="PolyForm-Noncommercial-1.0.0")
