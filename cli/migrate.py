"""Command-line interface for DBMigration."""

import click
import sys
import logging
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.nlp import NaturalLanguagePlanner
from src.agents import AgentRouter
from src.migration import DatabaseConnector
from src.config import get_config


# Initialize console
console = Console()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


@click.group()
@click.version_option(version="1.0.0")
def cli():
    """DBMigration - Oracle to PostgreSQL Migration Tool"""
    pass


@cli.command()
@click.option('--source', default='oracle', help='Source database type')
@click.option('--target', default='postgres', help='Target database type')
@click.option('--schema', help='Oracle schema name')
@click.option('--tables', help='Comma-separated list of tables')
@click.option('--schema-only', is_flag=True, help='Migrate schema only')
@click.option('--data-only', is_flag=True, help='Migrate data only')
@click.option('--validate', is_flag=True, help='Run validation after migration')
@click.option('--batch-size', default=1000, help='Batch size for data migration')
@click.option('--interactive', is_flag=True, help='Interactive mode with wizard')
def migrate(source, target, schema, tables, schema_only, data_only, validate, batch_size, interactive):
    """Run database migration"""
    
    console.print(Panel.fit(
        "[bold cyan]DBMigration[/bold cyan]\n"
        "[dim]Oracle to PostgreSQL Migration System[/dim]",
        border_style="cyan"
    ))
    
    if interactive:
        run_interactive_migration()
        return
    
    # Parse tables
    table_list = tables.split(',') if tables else []
    
    # Create migration plan
    tasks = []
    
    if not data_only:
        tasks.append({
            "description": "Migrate schema",
            "agent": "schema",
            "action": "migrate",
            "schema_name": schema or "",
            "tables": table_list
        })
    
    if not schema_only:
        tasks.append({
            "description": "Migrate data",
            "agent": "data",
            "action": "migrate",
            "tables": table_list,
            "batch_size": batch_size
        })
    
    if validate:
        tasks.append({
            "description": "Validate migration",
            "agent": "validation",
            "action": "validate",
            "tables": table_list,
            "checks": ["row_count", "schema", "sample_data"]
        })
    
    # Execute migration
    try:
        db_connector = DatabaseConnector()
        router = AgentRouter(db_connector)
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            
            for task in tasks:
                task_id = progress.add_task(f"[cyan]{task['description']}...", total=None)
                
                result = router.process_task(task)
                
                if result.get("status") == "success":
                    progress.update(task_id, description=f"[green]✓ {task['description']}")
                else:
                    progress.update(task_id, description=f"[red]✗ {task['description']}")
                    console.print(f"[red]Error: {result.get('message', 'Unknown error')}[/red]")
        
        console.print("\n[bold green]✓ Migration completed![/bold green]")
        
    except Exception as e:
        console.print(f"\n[bold red]✗ Migration failed: {str(e)}[/bold red]")
        sys.exit(1)


@cli.command()
@click.argument('query')
@click.option('--explain', is_flag=True, help='Provide explanation of changes')
def convert_query(query, explain):
    """Convert Oracle SQL query to PostgreSQL"""
    
    console.print(Panel.fit(
        "[bold cyan]SQL Query Conversion[/bold cyan]",
        border_style="cyan"
    ))
    
    try:
        router = AgentRouter()
        
        result = router.process_task({
            "agent": "query",
            "action": "convert",
            "query": query,
            "explain": explain
        })
        
        if result.get("status") == "success":
            console.print("\n[bold]Oracle Query:[/bold]")
            console.print(Panel(result.get("oracle_query", ""), border_style="yellow"))
            
            console.print("\n[bold]PostgreSQL Query:[/bold]")
            console.print(Panel(result.get("postgresql_query", ""), border_style="green"))
            
            if explain and result.get("explanation"):
                console.print("\n[bold]Explanation:[/bold]")
                console.print(result.get("explanation"))
        else:
            console.print(f"[red]Error: {result.get('message', 'Unknown error')}[/red]")
            sys.exit(1)
            
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        sys.exit(1)


@cli.command()
def validate():
    """Validate existing migration"""
    
    console.print(Panel.fit(
        "[bold cyan]Migration Validation[/bold cyan]",
        border_style="cyan"
    ))
    
    try:
        db_connector = DatabaseConnector()
        router = AgentRouter(db_connector)
        
        # Get list of tables
        tables = db_connector.get_tables()
        
        console.print(f"\n[cyan]Validating {len(tables)} tables...[/cyan]\n")
        
        result = router.process_task({
            "agent": "validation",
            "action": "validate",
            "tables": tables,
            "checks": ["row_count", "schema", "sample_data"]
        })
        
        if result.get("status") == "success":
            # Display results in table
            table = Table(title="Validation Results")
            table.add_column("Table", style="cyan")
            table.add_column("Row Count", style="magenta")
            table.add_column("Schema", style="magenta")
            table.add_column("Sample Data", style="magenta")
            
            for val_result in result.get("validation_results", []):
                table_name = val_result["table"]
                checks = val_result.get("checks", {})
                
                row_count = "✓" if checks.get("row_count", {}).get("match") else "✗"
                schema = "✓" if checks.get("schema", {}).get("columns_match") else "✗"
                sample = "✓" if checks.get("sample_data", {}).get("match_percentage", 0) > 95 else "✗"
                
                table.add_row(table_name, row_count, schema, sample)
            
            console.print(table)
            
            console.print(f"\n[bold]Quality Assessment:[/bold]")
            console.print(result.get("quality_assessment", "No assessment available"))
            
        else:
            console.print(f"[red]Validation failed: {result.get('message')}[/red]")
            sys.exit(1)
            
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        sys.exit(1)


def run_interactive_migration():
    """Run interactive migration wizard"""
    
    console.print("\n[bold cyan]🧙 Interactive Migration Wizard[/bold cyan]\n")
    
    # Get user input
    console.print("[yellow]Describe your migration task in natural language:[/yellow]")
    user_request = input("> ")
    
    try:
        # Create plan
        console.print("\n[cyan]Creating migration plan...[/cyan]")
        planner = NaturalLanguagePlanner()
        plan = planner.create_plan(user_request)
        
        # Display plan
        console.print(f"\n[bold]Intent:[/bold] {plan.intent}")
        
        if plan.estimated_duration:
            console.print(f"[bold]Estimated Duration:[/bold] {plan.estimated_duration}")
        
        console.print("\n[bold]Tasks:[/bold]")
        for i, task in enumerate(plan.tasks, 1):
            console.print(f"  {i}. {task.description} [dim]({task.agent}/{task.action})[/dim]")
        
        if plan.notes:
            console.print(f"\n[yellow]Note: {plan.notes}[/yellow]")
        
        # Get approval
        console.print("\n[bold]Approve this plan?[/bold] [green](y)[/green]/[red](n)[/red]")
        approval = input("> ").lower()
        
        if approval != 'y':
            console.print("[yellow]Migration cancelled.[/yellow]")
            return
        
        # Execute plan
        console.print("\n[cyan]Executing migration plan...[/cyan]\n")
        
        db_connector = DatabaseConnector()
        router = AgentRouter(db_connector)
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            
            for task in plan.tasks:
                task_id = progress.add_task(f"[cyan]{task.description}...", total=None)
                
                task_dict = {
                    "agent": task.agent,
                    "action": task.action,
                    **task.parameters
                }
                
                result = router.process_task(task_dict)
                
                if result.get("status") == "success":
                    progress.update(task_id, description=f"[green]✓ {task.description}")
                else:
                    progress.update(task_id, description=f"[red]✗ {task.description}")
        
        console.print("\n[bold green]✓ Migration completed![/bold green]")
        
    except Exception as e:
        console.print(f"\n[bold red]✗ Error: {str(e)}[/bold red]")
        sys.exit(1)


def main():
    """Main entry point"""
    cli()


if __name__ == '__main__':
    main()
