import itertools
import sys
import traceback

import ckan.logic as logic
import ckan.model as model
import click


def get_commands():
    return [stadtzhtheme]


@click.group()
def stadtzhtheme():
    pass


@stadtzhtheme.command("cleanup_datastore")
def cleanup_datastore():
    user = logic.get_action("get_site_user")({"ignore_auth": True}, {})
    context = {"model": model, "session": model.Session, "user": user["name"]}
    try:
        logic.check_access("datastore_delete", context)
        logic.check_access("resource_show", context)
    except logic.NotAuthorized:
        click.echo("User is not authorized to perform this action.")
        sys.exit(1)

    # query datastore to get all resources from the _table_metadata
    resource_id_list = []
    try:
        for offset in itertools.count(start=0, step=100):
            click.echo("Load metadata records from datastore (offset: %s)" % offset)
            record_list, has_next_page = _get_datastore_table_page(context, offset)
            resource_id_list.extend(record_list)
            if not has_next_page:
                break
    except Exception as e:
        click.echo(
            "Error while gathering resources: %s / %s"
            % (str(e), traceback.format_exc())
        )

    # delete the rows of the orphaned datastore tables
    delete_count = 0
    for resource_id in resource_id_list:
        try:
            logic.check_access("datastore_delete", context)
            logic.get_action("datastore_delete")(
                context, {"resource_id": resource_id, "force": True}
            )
            click.echo("Table '%s' deleted (not dropped)" % resource_id)
            delete_count += 1
        except Exception as e:
            click.echo(
                "Error while deleting datastore resource %s: %s / %s"
                % (resource_id, str(e), traceback.format_exc())
            )
            continue

    click.echo("Deleted content of %s tables" % delete_count)


def _get_datastore_table_page(context, offset=0):
    # query datastore to get all resources from the _table_metadata
    result = logic.get_action("datastore_search")(
        context, {"resource_id": "_table_metadata", "offset": offset}
    )

    resource_id_list = []
    for record in result["records"]:
        try:
            # ignore 'alias' records
            if record["alias_of"]:
                continue

            logic.check_access("resource_show", context)
            logic.get_action("resource_show")(context, {"id": record["name"]})
            click.echo("Resource '%s' found" % record["name"])
        except logic.NotFound:
            resource_id_list.append(record["name"])
            click.echo("Resource '%s' *not* found" % record["name"])
        except logic.NotAuthorized:
            click.echo("User is not authorized to perform this action.")
        except (KeyError, AttributeError) as e:
            click.echo("Error while handling record %s: %s" % (record, str(e)))
            continue

    # are there more records?
    has_next_page = len(result["records"]) > 0

    return resource_id_list, has_next_page
