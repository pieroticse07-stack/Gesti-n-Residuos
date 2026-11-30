import { TestBed } from '@angular/core/testing';
import { Report } from '../../interfaces/platform';
import { ReportActivity, reportActivity } from './report-activity';

const today = new Date('2026-11-30T16:00:00Z');
const report = (fechaReporte: string, revision = 'pendiente', nombreEstado = 'pendiente') =>
  ({ fechaReporte, revision, nombreEstado }) as Report;

describe('Actividad de reportes del administrador', () => {
  it('agrupa por fecha de Huancayo, completa días sin actividad y omite fechas inválidas o fuera del período', () => {
    const days = reportActivity(
      [
        report('2026-11-30T02:00:00Z'), // 29 de noviembre en Huancayo.
        report('2026-11-30T15:00:00Z'),
        report('2026-11-24T05:00:00Z'),
        report('2026-11-23T15:00:00Z'),
        report('2026-12-01T15:00:00Z'),
        report('fecha inválida'),
      ],
      7,
      today,
    );
    expect(days).toHaveLength(7);
    expect(days.map((day) => day.total)).toEqual([1, 0, 0, 0, 0, 1, 1]);
    expect(days[0].date).toBe('2026-11-24');
    expect(days[6].date).toBe('2026-11-30');
  });

  it('distingue revisión pendiente y resolución aprobada sin contar rechazados como resueltos', () => {
    const days = reportActivity(
      [
        report('2026-11-30T15:00:00Z'),
        report('2026-11-30T15:00:00Z', 'aprobado', 'resuelto'),
        report('2026-11-30T15:00:00Z', 'rechazado', 'resuelto'),
        report('2026-11-30T15:00:00Z', 'aprobado', 'en proceso'),
      ],
      7,
      today,
    );
    expect(days[6]).toMatchObject({ total: 4, pending: 1, inProgress: 1, resolved: 1 });
  });

  function setup(reports: Report[] = []) {
    TestBed.configureTestingModule({ imports: [ReportActivity] });
    const fixture = TestBed.createComponent(ReportActivity);
    fixture.componentRef.setInput('reports', reports);
    fixture.componentRef.setInput('summary', {
      total: 50,
      revision_pendiente: 12,
      en_proceso: 5,
      resueltos: 20,
    });
    fixture.componentRef.setInput('updated', today);
    fixture.componentRef.setInput('ready', true);
    fixture.detectChanges();
    return fixture;
  }

  it('cambia de período sin alterar los totales generales y actualiza la tabla accesible', () => {
    const fixture = setup([report('2026-11-10T15:00:00Z'), report('2026-11-30T15:00:00Z')]);
    expect(fixture.componentInstance.periodTotal('total')).toBe(1);
    const buttons = fixture.nativeElement.querySelectorAll(
      '.periods button',
    ) as NodeListOf<HTMLButtonElement>;
    buttons[1].click();
    fixture.detectChanges();
    expect(fixture.componentInstance.periodTotal('total')).toBe(2);
    expect(fixture.componentInstance.days()).toHaveLength(30);
    expect(fixture.nativeElement.querySelectorAll('tbody tr')).toHaveLength(30);
    expect(fixture.nativeElement.querySelector('.stat strong').textContent).toBe('50');
    expect(buttons[1].getAttribute('aria-pressed')).toBe('true');
  });

  it('muestra ceros y un mensaje honesto sin inventar puntos ni porcentajes cuando no hay datos', () => {
    const fixture = setup();
    expect(fixture.nativeElement.querySelector('.empty-chart').textContent).toContain(
      'Sin reportes',
    );
    expect(fixture.componentInstance.periodTotal('total')).toBe(0);
    expect(fixture.componentInstance.line('total')).not.toContain('NaN');
    expect(fixture.componentInstance.line('total')).not.toContain('Infinity');
  });

  it('no presenta la ausencia de una respuesta como cero reportes', () => {
    const fixture = setup();
    fixture.componentRef.setInput('ready', false);
    fixture.componentRef.setInput('loading', true);
    fixture.detectChanges();
    expect(fixture.nativeElement.querySelector('.stat strong').textContent).toBe('—');
    expect(fixture.nativeElement.querySelector('svg[role="group"]')).toBeNull();
    expect(fixture.nativeElement.textContent).toContain('Cargando gráfica');
    fixture.componentRef.setInput('loading', false);
    fixture.detectChanges();
    expect(fixture.nativeElement.textContent).toContain('No se pudo cargar');
  });

  it('recalcula la gráfica con los datos recibidos al actualizar', () => {
    const fixture = setup();
    fixture.componentRef.setInput('reports', [report('2026-11-30T15:00:00Z')]);
    fixture.detectChanges();
    expect(fixture.componentInstance.periodTotal('total')).toBe(1);
    expect(fixture.nativeElement.querySelector('.metric-total .empty-chart')).toBeNull();
    fixture.componentInstance.selected.set({ series: 'total', index: 6 });
    fixture.detectChanges();
    expect(fixture.nativeElement.querySelector('.day-detail').textContent).toContain('1 reporte');
  });

  it('advierte cuando la lista de 1000 reportes no cubre el total del sistema', () => {
    const fixture = setup(Array.from({ length: 1000 }, () => report('2026-11-30T15:00:00Z')));
    fixture.componentRef.setInput('summary', { total: 1200 });
    fixture.detectChanges();
    expect(fixture.nativeElement.textContent).toContain('últimos 1 000 reportes');
  });

  it('cada tarjeta tiene su propia gráfica, valores y escala, incluyendo en proceso', () => {
    const fixture = setup([
      report('2026-11-29T15:00:00Z'),
      report('2026-11-30T15:00:00Z', 'aprobado', 'en proceso'),
      report('2026-11-30T15:00:00Z', 'aprobado', 'resuelto'),
      report('2026-11-30T15:00:00Z', 'rechazado', 'en proceso'),
    ]);
    const element = fixture.nativeElement as HTMLElement;
    expect(element.querySelectorAll('.stat svg[role="group"]')).toHaveLength(4);
    const component = fixture.componentInstance;
    expect(component.periodTotal('total')).toBe(4);
    expect(component.periodTotal('pending')).toBe(1);
    expect(component.periodTotal('inProgress')).toBe(1);
    expect(component.periodTotal('resolved')).toBe(1);
    expect(component.line('total')).not.toEqual(component.line('pending'));
    component.selected.set({ series: 'pending', index: 5 });
    fixture.detectChanges();
    expect(element.querySelector('.metric-pending .day-detail')?.textContent).toContain(
      '1 reporte',
    );
    expect(element.querySelector('.metric-total .day-detail')?.textContent).toContain('3 reportes');
  });
});
