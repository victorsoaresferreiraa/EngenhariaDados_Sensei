"""
⏰ Módulo de Agendamento e Jobs Automáticos
==========================================

Sistema de jobs automáticos para execução do pipeline ETL.
Implementa agendamento robusto com APScheduler.
"""

from .jobs import JobScheduler

__all__ = ['JobScheduler']
