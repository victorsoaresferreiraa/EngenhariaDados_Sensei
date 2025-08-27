"""
📊 Componentes de Dashboard Corporativo
======================================

Componentes visuais reutilizáveis para dashboard executivo.
Implementa gráficos profissionais usando Plotly seguindo padrões corporativos.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import numpy as np

from ..monitoring.logger import get_logger
from ..config.settings import get_settings


class DashboardComponents:
    """
    📊 Componentes Visuais Corporativos
    
    Biblioteca de componentes reutilizáveis para dashboards executivos:
    - Gráficos de tendências
    - KPIs visuais
    - Tabelas interativas
    - Métricas de performance
    - Alertas visuais
    """
    
    def __init__(self):
        """
        🚀 Inicializa os componentes do dashboard
        """
        self.logger = get_logger(self.__class__.__name__)
        self.settings = get_settings()
        
        # 🎨 Paleta de cores corporativa
        self.color_palette = {
            'primary': '#1f77b4',
            'success': '#2ca02c', 
            'warning': '#ff7f0e',
            'danger': '#d62728',
            'info': '#17becf',
            'secondary': '#7f7f7f',
            'light': '#bcbd22',
            'dark': '#8c564b'
        }
        
        # 📊 Configurações padrão de gráficos
        self.default_layout = {
            'font': {'family': 'Arial, sans-serif', 'size': 12},
            'plot_bgcolor': 'rgba(0,0,0,0)',
            'paper_bgcolor': 'rgba(0,0,0,0)',
            'margin': {'l': 50, 'r': 50, 't': 50, 'b': 50},
            'showlegend': True,
            'hovermode': 'x unified'
        }
        
        self.logger.info("📊 DashboardComponents inicializado")
    
    def create_price_trend_chart(self, data: pd.DataFrame) -> go.Figure:
        """
        📈 Cria gráfico de tendência de preços
        
        Args:
            data: DataFrame com colunas ['product_name', 'current_price', 'timestamp']
            
        Returns:
            go.Figure: Gráfico Plotly
        """
        try:
            if data.empty:
                return self._create_empty_chart("Nenhum dado de preço disponível")
            
            fig = px.line(
                data,
                x='timestamp',
                y='current_price', 
                color='product_name',
                title='📈 Tendência de Preços por Produto',
                labels={
                    'timestamp': 'Data/Hora',
                    'current_price': 'Preço (R$)',
                    'product_name': 'Produto'
                },
                color_discrete_sequence=px.colors.qualitative.Set1
            )
            
            # Aplicar layout corporativo
            fig.update_layout(
                **self.default_layout,
                title_font_size=16,
                title_x=0.5,
                xaxis_title_font_size=14,
                yaxis_title_font_size=14,
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1
                )
            )
            
            # Formatação do eixo Y para moeda
            fig.update_yaxis(tickformat=',.2f', tickprefix='R$ ')
            
            # Adicionar hover customizado
            fig.update_traces(
                hovertemplate='<b>%{fullData.name}</b><br>' +
                              'Data: %{x}<br>' +
                              'Preço: R$ %{y:,.2f}<br>' +
                              '<extra></extra>'
            )
            
            self.logger.debug(f"📈 Gráfico de tendência criado com {len(data)} pontos")
            return fig
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao criar gráfico de tendência: {str(e)}")
            return self._create_error_chart(f"Erro: {str(e)}")
    
    def create_savings_chart(self, data: pd.DataFrame) -> go.Figure:
        """
        🏆 Cria gráfico de ranking de economia
        
        Args:
            data: DataFrame com colunas ['product_name', 'savings_amount', 'discount_percentage']
            
        Returns:
            go.Figure: Gráfico de barras
        """
        try:
            if data.empty:
                return self._create_empty_chart("Nenhum dado de economia disponível")
            
            # Ordenar por economia (decrescente)
            data_sorted = data.sort_values('savings_amount', ascending=True)
            
            fig = go.Figure()
            
            # Adicionar barras com cores baseadas na economia
            fig.add_trace(go.Bar(
                y=data_sorted['product_name'],
                x=data_sorted['savings_amount'],
                orientation='h',
                marker=dict(
                    color=data_sorted['savings_amount'],
                    colorscale='RdYlGn',
                    colorbar=dict(title="Economia (R$)")
                ),
                text=[f'R$ {val:.2f}' for val in data_sorted['savings_amount']],
                textposition='auto',
                hovertemplate='<b>%{y}</b><br>' +
                              'Economia: R$ %{x:,.2f}<br>' +
                              '<extra></extra>'
            ))
            
            fig.update_layout(
                **self.default_layout,
                title='🏆 Ranking de Economia por Produto',
                title_font_size=16,
                title_x=0.5,
                xaxis_title='Economia (R$)',
                yaxis_title='Produtos',
                height=400 + (len(data_sorted) * 25)  # Altura dinâmica
            )
            
            # Formatação do eixo X
            fig.update_xaxis(tickformat=',.2f', tickprefix='R$ ')
            
            self.logger.debug(f"🏆 Gráfico de economia criado com {len(data)} produtos")
            return fig
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao criar gráfico de economia: {str(e)}")
            return self._create_error_chart(f"Erro: {str(e)}")
    
    def create_kpi_metrics_chart(self, metrics: Dict[str, float]) -> go.Figure:
        """
        📊 Cria dashboard de KPIs visuais
        
        Args:
            metrics: Dicionário com métricas {nome: valor}
            
        Returns:
            go.Figure: Dashboard de indicadores
        """
        try:
            if not metrics:
                return self._create_empty_chart("Nenhuma métrica disponível")
            
            # Criar subplots para múltiplos indicadores
            cols = min(len(metrics), 4)
            rows = (len(metrics) + cols - 1) // cols
            
            fig = make_subplots(
                rows=rows,
                cols=cols,
                specs=[[{"type": "indicator"}] * cols for _ in range(rows)],
                subplot_titles=list(metrics.keys())
            )
            
            # Adicionar cada KPI como indicador
            for i, (name, value) in enumerate(metrics.items()):
                row = i // cols + 1
                col = i % cols + 1
                
                # Determinar cor baseada no tipo de métrica
                color = self._get_kpi_color(name, value)
                
                fig.add_trace(
                    go.Indicator(
                        mode="number+gauge",
                        value=value,
                        number={'font': {'size': 40}},
                        gauge={
                            'axis': {'range': [None, self._get_kpi_max(name, value)]},
                            'bar': {'color': color},
                            'bgcolor': "lightgray",
                            'borderwidth': 2,
                            'bordercolor': "gray",
                            'steps': [
                                {'range': [0, value * 0.5], 'color': "lightgray"},
                                {'range': [value * 0.5, value * 0.8], 'color': "gray"}
                            ],
                            'threshold': {
                                'line': {'color': "red", 'width': 4},
                                'thickness': 0.75,
                                'value': value * 0.9
                            }
                        }
                    ),
                    row=row, col=col
                )
            
            fig.update_layout(
                **self.default_layout,
                title='📊 Dashboard de KPIs',
                title_font_size=16,
                title_x=0.5,
                height=300 * rows
            )
            
            self.logger.debug(f"📊 Dashboard KPI criado com {len(metrics)} métricas")
            return fig
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao criar dashboard KPI: {str(e)}")
            return self._create_error_chart(f"Erro: {str(e)}")
    
    def create_data_quality_chart(self, quality_data: Dict[str, Any]) -> go.Figure:
        """
        ✅ Cria gráfico de qualidade de dados
        
        Args:
            quality_data: Dados de qualidade com validações
            
        Returns:
            go.Figure: Gráfico de qualidade
        """
        try:
            if not quality_data or 'validations' not in quality_data:
                return self._create_empty_chart("Nenhum dado de qualidade disponível")
            
            validations = quality_data['validations']
            
            # Preparar dados para o gráfico
            validation_names = [v['name'].replace('_', ' ').title() for v in validations]
            scores = [v['score'] for v in validations]
            statuses = [v['status'] for v in validations]
            
            # Cores baseadas no status
            colors = [
                self.color_palette['success'] if status == 'passed'
                else self.color_palette['warning'] if status == 'warning'
                else self.color_palette['danger']
                for status in statuses
            ]
            
            fig = go.Figure()
            
            # Gráfico de barras horizontais
            fig.add_trace(go.Bar(
                y=validation_names,
                x=scores,
                orientation='h',
                marker=dict(color=colors),
                text=[f'{score:.1f}%' for score in scores],
                textposition='auto',
                hovertemplate='<b>%{y}</b><br>' +
                              'Score: %{x:.1f}%<br>' +
                              'Status: %{customdata}<br>' +
                              '<extra></extra>',
                customdata=statuses
            ))
            
            # Linha de referência para threshold
            threshold = quality_data.get('threshold', 80)
            fig.add_vline(
                x=threshold,
                line_dash="dash",
                line_color="red",
                annotation_text=f"Threshold: {threshold}%"
            )
            
            fig.update_layout(
                **self.default_layout,
                title=f'✅ Qualidade dos Dados - Score Geral: {quality_data.get("overall_score", 0):.1f}%',
                title_font_size=16,
                title_x=0.5,
                xaxis_title='Score de Qualidade (%)',
                yaxis_title='Validações',
                xaxis=dict(range=[0, 100]),
                height=400 + (len(validation_names) * 25)
            )
            
            self.logger.debug(f"✅ Gráfico de qualidade criado com {len(validations)} validações")
            return fig
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao criar gráfico de qualidade: {str(e)}")
            return self._create_error_chart(f"Erro: {str(e)}")
    
    def create_system_health_chart(self, health_metrics: Dict[str, float]) -> go.Figure:
        """
        💚 Cria gráfico de saúde do sistema
        
        Args:
            health_metrics: Métricas de saúde {componente: score}
            
        Returns:
            go.Figure: Gráfico radar de saúde
        """
        try:
            if not health_metrics:
                return self._create_empty_chart("Nenhuma métrica de saúde disponível")
            
            # Preparar dados para gráfico radar
            categories = list(health_metrics.keys())
            values = list(health_metrics.values())
            
            fig = go.Figure()
            
            fig.add_trace(go.Scatterpolar(
                r=values,
                theta=categories,
                fill='toself',
                fillcolor='rgba(31, 119, 180, 0.2)',
                line=dict(color='rgb(31, 119, 180)'),
                name='Saúde do Sistema'
            ))
            
            fig.update_layout(
                polar=dict(
                    radialaxis=dict(
                        visible=True,
                        range=[0, 100],
                        ticksuffix='%'
                    )
                ),
                **self.default_layout,
                title='💚 Saúde do Sistema',
                title_font_size=16,
                title_x=0.5,
                showlegend=False
            )
            
            self.logger.debug(f"💚 Gráfico de saúde criado com {len(health_metrics)} métricas")
            return fig
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao criar gráfico de saúde: {str(e)}")
            return self._create_error_chart(f"Erro: {str(e)}")
    
    def create_performance_timeline(self, performance_data: List[Dict[str, Any]]) -> go.Figure:
        """
        ⏱️ Cria timeline de performance
        
        Args:
            performance_data: Lista com dados de performance
            
        Returns:
            go.Figure: Gráfico de timeline
        """
        try:
            if not performance_data:
                return self._create_empty_chart("Nenhum dado de performance disponível")
            
            df = pd.DataFrame(performance_data)
            
            fig = go.Figure()
            
            # Tempo de resposta
            if 'response_time' in df.columns:
                fig.add_trace(go.Scatter(
                    x=df['timestamp'],
                    y=df['response_time'],
                    mode='lines+markers',
                    name='Tempo de Resposta (ms)',
                    line=dict(color=self.color_palette['primary']),
                    hovertemplate='Tempo: %{x}<br>Resposta: %{y:.2f}ms<extra></extra>'
                ))
            
            # CPU usage se disponível
            if 'cpu_usage' in df.columns:
                fig.add_trace(go.Scatter(
                    x=df['timestamp'],
                    y=df['cpu_usage'],
                    mode='lines+markers',
                    name='CPU (%)',
                    yaxis='y2',
                    line=dict(color=self.color_palette['warning']),
                    hovertemplate='Tempo: %{x}<br>CPU: %{y:.1f}%<extra></extra>'
                ))
            
            fig.update_layout(
                **self.default_layout,
                title='⏱️ Performance do Sistema ao Longo do Tempo',
                title_font_size=16,
                title_x=0.5,
                xaxis_title='Timestamp',
                yaxis_title='Tempo de Resposta (ms)',
                yaxis2=dict(
                    title='CPU (%)',
                    overlaying='y',
                    side='right'
                ) if 'cpu_usage' in df.columns else None
            )
            
            self.logger.debug(f"⏱️ Timeline de performance criado com {len(performance_data)} pontos")
            return fig
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao criar timeline de performance: {str(e)}")
            return self._create_error_chart(f"Erro: {str(e)}")
    
    def create_error_distribution_chart(self, error_data: Dict[str, int]) -> go.Figure:
        """
        🚨 Cria gráfico de distribuição de erros
        
        Args:
            error_data: Dicionário com tipos de erro e contagens
            
        Returns:
            go.Figure: Gráfico de pizza
        """
        try:
            if not error_data:
                return self._create_empty_chart("Nenhum erro para exibir")
            
            fig = go.Figure()
            
            fig.add_trace(go.Pie(
                labels=list(error_data.keys()),
                values=list(error_data.values()),
                hole=0.4,
                marker=dict(
                    colors=px.colors.qualitative.Set3,
                    line=dict(color='#000000', width=2)
                ),
                textinfo='label+percent+value',
                hovertemplate='<b>%{label}</b><br>' +
                              'Quantidade: %{value}<br>' +
                              'Percentual: %{percent}<br>' +
                              '<extra></extra>'
            ))
            
            fig.update_layout(
                **self.default_layout,
                title='🚨 Distribuição de Erros',
                title_font_size=16,
                title_x=0.5,
                annotations=[dict(text='Erros', x=0.5, y=0.5, font_size=20, showarrow=False)]
            )
            
            self.logger.debug(f"🚨 Gráfico de erros criado com {len(error_data)} tipos")
            return fig
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao criar gráfico de erros: {str(e)}")
            return self._create_error_chart(f"Erro: {str(e)}")
    
    def display_metric_card(self, title: str, value: Any, delta: Optional[str] = None, 
                          delta_color: str = "normal") -> None:
        """
        📊 Exibe cartão de métrica usando Streamlit
        
        Args:
            title: Título da métrica
            value: Valor da métrica
            delta: Variação (opcional)
            delta_color: Cor da variação
        """
        try:
            st.metric(
                label=title,
                value=value,
                delta=delta,
                delta_color=delta_color
            )
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao exibir métrica {title}: {str(e)}")
            st.error(f"Erro ao carregar métrica: {title}")
    
    def display_status_indicator(self, status: str, message: str) -> None:
        """
        🚦 Exibe indicador de status
        
        Args:
            status: Status (success, warning, error, info)
            message: Mensagem do status
        """
        try:
            if status == "success":
                st.success(message)
            elif status == "warning":
                st.warning(message)
            elif status == "error":
                st.error(message)
            elif status == "info":
                st.info(message)
            else:
                st.write(message)
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao exibir status: {str(e)}")
            st.error("Erro ao exibir status")
    
    def create_data_table(self, data: pd.DataFrame, title: str, 
                         max_rows: int = 100) -> None:
        """
        📋 Cria tabela de dados interativa
        
        Args:
            data: DataFrame com dados
            title: Título da tabela
            max_rows: Máximo de linhas a exibir
        """
        try:
            st.subheader(title)
            
            if data.empty:
                st.info("📋 Nenhum dado disponível para exibir")
                return
            
            # Limita número de linhas se necessário
            if len(data) > max_rows:
                st.warning(f"⚠️ Exibindo apenas {max_rows} de {len(data)} registros")
                data = data.head(max_rows)
            
            # Exibe tabela interativa
            st.dataframe(
                data,
                use_container_width=True,
                hide_index=True
            )
            
            # Informações adicionais
            st.caption(f"📊 Total de registros: {len(data)}")
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao criar tabela {title}: {str(e)}")
            st.error(f"Erro ao carregar tabela: {title}")
    
    def _create_empty_chart(self, message: str) -> go.Figure:
        """
        📝 Cria gráfico vazio com mensagem
        """
        fig = go.Figure()
        
        fig.add_annotation(
            text=message,
            xref="paper", yref="paper",
            x=0.5, y=0.5,
            xanchor='center', yanchor='middle',
            font=dict(size=16, color="gray")
        )
        
        fig.update_layout(
            **self.default_layout,
            xaxis={'visible': False},
            yaxis={'visible': False},
            height=400
        )
        
        return fig
    
    def _create_error_chart(self, error_message: str) -> go.Figure:
        """
        ❌ Cria gráfico de erro
        """
        fig = go.Figure()
        
        fig.add_annotation(
            text=f"❌ {error_message}",
            xref="paper", yref="paper",
            x=0.5, y=0.5,
            xanchor='center', yanchor='middle',
            font=dict(size=16, color="red")
        )
        
        fig.update_layout(
            **self.default_layout,
            xaxis={'visible': False},
            yaxis={'visible': False},
            height=400
        )
        
        return fig
    
    def _get_kpi_color(self, name: str, value: float) -> str:
        """
        🎨 Determina cor baseada no tipo de KPI
        """
        name_lower = name.lower()
        
        if 'error' in name_lower or 'failed' in name_lower:
            return self.color_palette['danger'] if value > 5 else self.color_palette['success']
        elif 'success' in name_lower or 'health' in name_lower:
            return self.color_palette['success'] if value > 80 else self.color_palette['warning']
        elif 'savings' in name_lower or 'economy' in name_lower:
            return self.color_palette['success']
        else:
            return self.color_palette['primary']
    
    def _get_kpi_max(self, name: str, value: float) -> float:
        """
        📊 Determina valor máximo para gauge baseado no KPI
        """
        name_lower = name.lower()
        
        if 'percent' in name_lower or 'rate' in name_lower:
            return 100
        elif 'score' in name_lower:
            return 100
        else:
            return max(value * 1.2, 100)  # 20% acima do valor atual ou mínimo 100
