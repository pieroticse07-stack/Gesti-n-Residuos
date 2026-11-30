import { Component, computed, input, signal } from '@angular/core';
import { Report, Row } from '../../interfaces/platform';
import { Icon } from '../shared/icon';

const calendar = new Intl.DateTimeFormat('en-CA', {
  timeZone: 'America/Lima',
  year: 'numeric',
  month: '2-digit',
  day: '2-digit',
});
const label = new Intl.DateTimeFormat('es-PE', {
  timeZone: 'UTC',
  day: '2-digit',
  month: 'short',
});

export interface ActivityDay {
  date: string;
  label: string;
  total: number;
  pending: number;
  inProgress: number;
  resolved: number;
}
type Series = 'total' | 'pending' | 'inProgress' | 'resolved';

/** Fechas de registro en Huancayo; revisión y estado actuales, no transiciones históricas. */
export function reportActivity(reports: Report[], days: number, today: Date): ActivityDay[] {
  const end = new Date(`${calendar.format(today)}T00:00:00Z`);
  const buckets = Array.from({ length: days }, (_, index) => {
    const date = new Date(end);
    date.setUTCDate(date.getUTCDate() - days + index + 1);
    return {
      date: date.toISOString().slice(0, 10),
      label: label.format(date),
      total: 0,
      pending: 0,
      inProgress: 0,
      resolved: 0,
    };
  });
  const byDate = new Map(buckets.map((day) => [day.date, day]));
  for (const report of reports) {
    const registered = new Date(report.fechaReporte);
    if (!Number.isFinite(registered.getTime())) continue;
    const day = byDate.get(calendar.format(registered));
    if (!day) continue;
    day.total++;
    if (report.revision === 'pendiente') day.pending++;
    if (report.revision === 'aprobado' && report.nombreEstado === 'en proceso') day.inProgress++;
    if (report.revision === 'aprobado' && report.nombreEstado === 'resuelto') day.resolved++;
  }
  return buckets;
}

@Component({
  selector: 'app-report-activity',
  imports: [Icon],
  templateUrl: './report-activity.html',
  styleUrl: './report-activity.css',
})
export class ReportActivity {
  reports = input.required<Report[]>();
  summary = input.required<Row>();
  loading = input(false);
  ready = input(false);
  updated = input<Date | null>(null);
  period = signal<7 | 30>(7);
  selected = signal<{ series: Series; index: number } | null>(null);
  private clock = computed(() => this.updated() ?? new Date());
  days = computed(() => reportActivity(this.reports(), this.period(), this.clock()));
  labels = computed(() =>
    this.days()
      .map((day, index) => ({ ...day, index }))
      .filter(
        (day) =>
          day.index === 0 ||
          day.index === this.period() - 1 ||
          day.index === Math.floor(this.period() / 2),
      ),
  );
  metrics = computed(() => [
    {
      label: 'Reportes registrados',
      key: 'total',
      series: 'total' as const,
      icon: 'catalog',
      help: 'Total del sistema',
    },
    {
      label: 'Por revisar',
      key: 'revision_pendiente',
      series: 'pending' as const,
      icon: 'shield',
      help: 'Pendientes de decisión',
    },
    {
      label: 'En proceso',
      key: 'en_proceso',
      series: 'inProgress' as const,
      icon: 'truck',
      help: 'Con atención iniciada',
    },
    {
      label: 'Resueltos',
      key: 'resueltos',
      series: 'resolved' as const,
      icon: 'check',
      help: 'Con validación municipal',
    },
  ]);
  limited = computed(
    () => this.reports().length >= 1000 && Number(this.summary()['total']) > this.reports().length,
  );
  x(index: number) {
    return 32 + (index * 312) / (this.days().length - 1);
  }
  step(series: Series) {
    return Math.max(1, Math.ceil(Math.max(...this.days().map((day) => day[series])) / 2));
  }
  ticks(series: Series) {
    return [2, 1, 0].map((index) => ({
      value: index * this.step(series),
      y: 26 + (2 - index) * 48,
    }));
  }
  y(value: number, series: Series) {
    return 122 - (value / (this.step(series) * 2)) * 96;
  }
  line(series: Series) {
    return this.days()
      .map((day, index) => `${index ? 'L' : 'M'}${this.x(index)},${this.y(day[series], series)}`)
      .join(' ');
  }
  area(series: Series) {
    return `${this.line(series)} L344,122 L32,122 Z`;
  }
  periodTotal(series: Series) {
    return this.days().reduce((sum, day) => sum + day[series], 0);
  }
  active(series: Series) {
    const selected = this.selected();
    return this.days()[selected?.series === series ? selected.index : this.days().length - 1];
  }
  choosePeriod(days: 7 | 30) {
    this.period.set(days);
    this.selected.set(null);
  }
  dayDescription(day: ActivityDay, series: Series) {
    return `${day.label}: ${day[series]} ${day[series] === 1 ? 'reporte' : 'reportes'}`;
  }
}
