import csv
import os
from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Count
from django.conf import settings
from django.utils import timezone

from core.models import Feedback, Project

DEFAULT_EXPORT_DIR = getattr(settings, 'BASE_DIR', '.')

# OBS: Comando one-off que escrevi para limpar feedbacks anônimos duplicados
# por projeto (mantendo o mais antigo). Hoje não é usado em rotina.
# Pode ser removido com segurança se não for mais necessário.

class Command(BaseCommand):
    help = "Exporta e remove feedbacks anônimos duplicados por projeto (mantém o mais antigo). Use --dry-run para só listar."

    def add_arguments(self, parser):
        parser.add_argument('--dry-run', action='store_true', help='Só mostra o que seria feito, não deleta nada.')
        parser.add_argument('--export-dir', type=str, default=DEFAULT_EXPORT_DIR, help='Pasta para salvar CSVs (default: projeto BASE_DIR).')
        parser.add_argument('--limit', type=int, default=0, help='Limitar o número de projetos processados (0 = todos).')

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        export_dir = options['export_dir']
        limit = options['limit']

        timestamp = timezone.now().strftime('%Y%m%d_%H%M%S')
        export_path = os.path.join(export_dir, f'anon_feedbacks_duplicates_{timestamp}.csv')

        # Busca projetos que têm >1 feedback anônimo
        dups_qs = Feedback.objects.filter(user__isnull=True).values('project').annotate(cnt=Count('id')).filter(cnt__gt=1)
        if limit > 0:
            dups_qs = dups_qs[:limit]

        projects_to_fix = [d['project'] for d in dups_qs]
        total_projects = len(projects_to_fix)
        self.stdout.write(self.style.NOTICE(f'Encontrados {total_projects} projeto(s) com feedbacks anônimos duplicados.'))

        if total_projects == 0:
            return

        # Preparar CSV para exportar os registros que serão deletados
        fieldnames = ['project_id', 'project_name', 'feedback_id', 'created_at', 'rating', 'content']
        rows_exported = 0

        # Se dry_run apenas listamos
        if dry_run:
            for pid in projects_to_fix:
                project = Project.objects.filter(id=pid).first()
                fbs = Feedback.objects.filter(user__isnull=True, project_id=pid).order_by('created_at')
                self.stdout.write(f'Project {pid} ({getattr(project, "name", "")}): {fbs.count()} feedbacks (will keep id {fbs[0].id})')
            self.stdout.write(self.style.SUCCESS('Dry-run finalizado. Nenhuma alteração feita.'))
            return

        # Real: exportar e deletar (dentro de transaction por projeto para segurança)
        with open(export_path, 'w', encoding='utf-8', newline='') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()

            for pid in projects_to_fix:
                project = Project.objects.filter(id=pid).first()
                fbs = list(Feedback.objects.filter(user__isnull=True, project_id=pid).order_by('created_at'))
                if len(fbs) <= 1:
                    continue  # proteção

                # mantém o primeiro (mais antigo)
                keep = fbs[0]
                to_delete = fbs[1:]

                # exportar os que serão deletados
                for fb in to_delete:
                    writer.writerow({
                        'project_id': pid,
                        'project_name': getattr(project, 'name', ''),
                        'feedback_id': fb.id,
                        'created_at': fb.created_at.isoformat(),
                        'rating': fb.rating,
                        'content': (fb.content[:2000] if fb.content else ''),
                    })
                    rows_exported += 1

                # deletar os duplicados dentro de transaction
                with transaction.atomic():
                    ids_to_delete = [fb.id for fb in to_delete]
                    Feedback.objects.filter(id__in=ids_to_delete).delete()
                    self.stdout.write(self.style.SUCCESS(f'Project {pid}: kept {keep.id}, deleted {len(ids_to_delete)} feedback(s).'))

        self.stdout.write(self.style.NOTICE(f'Exported {rows_exported} row(s) to {export_path}'))
        self.stdout.write(self.style.SUCCESS('Operação concluída.'))