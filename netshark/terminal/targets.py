from dataclasses import dataclass, field


@dataclass(frozen=True)
class Target:
    """Описывает локальный учебный стенд.

    Attributes:
        name: Внутреннее имя стенда.
        hosts: Имена и адреса для поиска.
        data: Подготовленные ответы по типам данных.
    """

    name: str
    hosts: tuple[str, ...]
    data: dict[str, tuple[str, ...]] = field(default_factory=dict)


TARGETS: tuple[Target, ...] = (
    Target(
        name="kafka-server",
        hosts=("kafka.local", "10.0.0.12"),
        data={
            "services": ("kafka 2.0.01", "zookeeper 3.4.10"),
            "ports": ("9092/tcp open kafka", "2181/tcp open zookeeper"),
            "contact_data": ("admin@kafka.local",),
            "web_paths": (
                "/robots.txt [200]",
                "/wp-login.php [200]",
                "/.git/config [200]",
            ),
            "dns": (
                "kafka.local A 10.0.0.12",
                "mail.kafka.local MX 10 mail.kafka.local",
            ),
            "headers": ("Server: nginx/1.18.0", "X-Powered-By: PHP/8.1"),
            "robots": (
                "User-agent: *",
                "Disallow: /admin/",
                "Disallow: /.git/",
            ),
            "fuzz_paths": (
                "200  /",
                "200  /robots.txt",
                "200  /wp-login.php",
                "403  /.git/config",
            ),
            "whois": (
                "Domain: kafka.local",
                "Organization: Kafka Research Lab",
                "Contact: admin@kafka.local",
            ),
        },
    ),
    Target(
        name="wordpress-blog",
        hosts=("blog.example.com", "10.0.0.34"),
        data={
            "services": ("nginx 1.18.0", "php 8.1", "wordpress 6.4"),
            "ports": ("80/tcp open http", "443/tcp open https"),
            "contact_data": (
                "admin@blog.example.com",
                "support@blog.example.com",
            ),
            "web_paths": (
                "/wp-admin [302]",
                "/wp-login.php [200]",
                "/.git/config [200]",
            ),
            "dns": (
                "blog.example.com A 10.0.0.34",
                "www.example.com CNAME blog.example.com",
            ),
            "headers": ("Server: nginx/1.18.0", "X-Powered-By: PHP/8.1"),
            "fuzz_paths": (
                "200  /",
                "200  /robots.txt",
                "302  /wp-admin",
                "200  /wp-login.php",
                "403  /.git/config",
            ),
            "robots": ("User-agent: *", "Disallow: /wp-admin/"),
            "whois": (
                "Domain: blog.example.com",
                "Organization: Example Publishing",
                "Contact: admin@blog.example.com",
            ),
        },
    ),
    Target(
        name="public-dns",
        hosts=("8.8.8.8", "1.1.1.1"),
        data={
            "services": ("dns",),
            "ports": ("53/udp open domain",),
        },
    ),
)


def find_target(needle: str) -> Target | None:
    """Ищет стенд без учёта регистра.

    Args:
        needle: Имя стенда или один из его адресов.

    Returns:
        Найденный стенд или None.
    """
    needle = needle.lower()
    for t in TARGETS:
        if needle == t.name.lower() or needle in (h.lower() for h in t.hosts):
            return t
    return None
