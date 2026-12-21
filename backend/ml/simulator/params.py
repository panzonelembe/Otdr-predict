"""
Parâmetros e PRESSUPOSTOS do simulador.

Tudo o que está aqui é ASSUMIDO (valores típicos de literatura/prática), não medido.
Serve para demonstrar o método. Quando houver dados reais, estes valores devem ser
revistos com a Eng. Alda e, se possível, calibrados com medições reais.
"""
from __future__ import annotations

from dataclasses import dataclass, field


def _default_weights() -> dict:
    # Proporção de fibras por cenário (soma = 1.0)
    return {
        "healthy": 0.35,                      # sem anomalias, nunca falha
        "stable_event": 0.15,                 # tem um evento estável (parece falha, mas não piora)
        "tapping": 0.05,                      # degrau súbito (escuta), não é falha de serviço
        "degrade_repaired": 0.10,             # degrada mas é reparada antes de falhar
        "bend_to_failure": 0.10,              # curvatura que piora até falhar
        "dirty_connector_to_failure": 0.08,   # conector sujo que piora até falhar
        "bad_splice_to_failure": 0.09,        # emenda má que piora por degraus até falhar
        "sudden_cut": 0.08,                   # corte súbito, SEM sinais prévios (imprevisível)
    }


@dataclass(frozen=True)
class Config:
    # --- Geral ---
    seed: int = 42
    n_fibers: int = 200
    n_days: int = 180                 # janela de observação (1 medição/dia)
    horizon_days: int = 7             # H: "vai falhar nos próximos H dias?"
    start_date: str = "2026-01-01"
    measure_hour: int = 3
    missing_rate: float = 0.03        # dias sem medição
    tail_days: int = 30               # a falha pode ocorrer até 30 dias depois da janela
                                      # (os rótulos continuam correctos no fim da janela)

    # --- Fibra saudável ---
    wavelength_nm: int = 1650         # comprimento de onda de monitorização (como no dataset dela)
    atten_db_km: tuple = (0.25, 0.30)
    length_km: tuple = (2.0, 25.0)
    n_connectors: tuple = (2, 4)
    n_splices: tuple = (1, 4)
    connector_loss_db: tuple = (0.10, 0.25)
    splice_loss_db: tuple = (0.02, 0.10)
    connector_reflect_db: tuple = (-55.0, -45.0)
    splice_reflect_db: float = -70.0  # emenda: praticamente não reflecte
    seasonal_amp_db: tuple = (0.01, 0.05)   # variação sazonal (temperatura)

    # --- Limiares ---
    detection_loss_db: float = 0.05   # o OTDR só "vê" eventos acima disto
    anomaly_loss_db: float = 0.30     # acima disto o evento conta como anómalo (event_type != normal)
    fail_loss_db: float = 3.0         # perda de um evento a partir da qual há falha de serviço
    cut_loss_db: float = 40.0         # corte: sinal perdido (satura o alcance do OTDR)
    cut_reflect_db: float = -14.0     # reflexão de Fresnel na face partida
    dirty_reflect_end_db: float = -25.0

    # --- Medição ---
    snr_base_db: tuple = (15.0, 30.0)
    snr_daily_std: float = 1.5
    loss_noise_k: float = 0.5         # sigma_perda = k * 10^(-SNR/20)
    position_noise_m: float = 1.0
    pulse_widths_ns: tuple = (10, 30, 100)
    pulse_change_prob: float = 0.05   # medições feitas com outra largura de pulso
    pulse_bias_std_db: float = 0.04   # ...e que introduzem um pequeno desvio

    # --- Degradação ---
    degrade_days: tuple = (20, 90)    # duração da degradação até à falha

    weights: dict = field(default_factory=_default_weights)
