import json
import os

from dataclasses import asdict, dataclass
from enum import StrEnum

import dacite
import requests


class DeployEnv(StrEnum):
    PROD = "prod"
    PREPROD = "preprod"
    DEMO = "demo"


SITE_CONFIG_URLS = {
    DeployEnv.PROD: "https://{site}.data.gouv.fr/site-config.json",
    DeployEnv.PREPROD: "https://{site}.preprod.data.gouv.fr/site-config.json",
    DeployEnv.DEMO: "https://demo.{site}.data.gouv.fr/site-config.json",
}


@dataclass
class MetaConfig:
    keywords: str | None = None
    description: str | None = None
    robots: str | None = None

@dataclass
class RobotsTxtConfig:
    disallow: list[str] | None = None

@dataclass
class SitemapXmlConfig:
    topics_pages: list[str] | None = None
    datasets_pages: list[str] | None = None
    dataservices_pages: list[str] | None = None
    static_urls: list[str] | None = None

@dataclass
class SeoConfig:
    canonical_url: str
    meta: MetaConfig | None = None
    sitemap_xml: SitemapXmlConfig | None = None
    robots_txt: RobotsTxtConfig | None = None

@dataclass
class PageConfig:
    universe_query: dict | None = None

@dataclass
class DatagouvfrConfig:
    base_url: str

@dataclass
class StaticPageConfig:
    title: str
    id: str
    route: str
    url: str

@dataclass
class RouterConfig:
    static_pages: list[StaticPageConfig] | None

@dataclass
class WebsiteConfig:
    seo: SeoConfig
    router: RouterConfig

@dataclass
class Config:
    website: WebsiteConfig
    datagouvfr: DatagouvfrConfig
    pages: dict[str, PageConfig]


def parse_config() -> tuple[Config, str]:
    deploy_env = DeployEnv(os.getenv("ENV"))
    print(f"-> env: {deploy_env.value!r}")

    site = os.getenv("SITE")
    if not site:
        raise ValueError("SITE env var not set.")
    print(f"-> site: {site!r}")

    config_url = os.getenv("CONFIG_URL") or SITE_CONFIG_URLS[deploy_env].format(site=site)
    print(f"-> config url: {config_url!r}")

    try:
        r = requests.get(config_url, timeout=30)
        r.raise_for_status()
    except requests.RequestException as e:
        raise ValueError(f"Could not fetch config from {config_url}: {e}")

    # a site not serving /site-config.json answers 200 with its fallback HTML page
    try:
        config_dict = r.json()
    except ValueError as e:
        content_type = r.headers.get("Content-Type")
        raise ValueError(f"Config at {config_url} is not JSON (Content-Type: {content_type!r}): {e}")

    config = dacite.from_dict(Config, config_dict)

    print(f"-> seo config:\n{json.dumps(asdict(config.website.seo), indent=2, ensure_ascii=False)}")

    # config object, site/env path like ecologie/prod
    return config, f"{site}/{deploy_env.value}"
