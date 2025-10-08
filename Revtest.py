# -*- coding: UTF-8 -*-
# pylint: disable=import-error,invalid-name,broad-except,superfluous-parents

import datetime
from Autodesk.revit.db import Viewport, Viewsheet, FilteredElementCollector
from pyrevit import coreutils, script, revit, DB, DOCS
from pyrevit import framework
from pyrevit.preflight import PreflightTestCase
from pyrevit.preflight import (Basetest,TestPass,TestFail,TestFailWith)

from pyrevit.compat import safe_strtype


doc = DOCS.doc



def grids_collector(document=doc):
    grids = DB.FilteredElementCollector(document).OfCategory(DB.BuiltInCategory.OST_Grids).WhereElementIsNotElementType()
    return grids


def grids_count(document=doc):
    grids = grids_collector(document)
    count = grids.GetElementCount()
    return count

def grids_names(document=doc):
    grids = grids_collector(document)
    grids_names = []
    for grid in grids:
        grids_names.append(grid.Name)
    return grids_names


def grids_types(document=doc):
    grids = grids_collector(document)
    grids_types = []
    for grid in grids:
        grid_type = document.GetElement(grid.GetTypeId())
        # grid_type = grid.get_Parameter(DB.BuiltInParameter.ELEM_TYPE_PARAM).AsElement()
        grids_types.append(grid_type.get_Parameter(DB.BuiltInParameter.SYMBOL_NAME_PARAM).AsString())
    return grids_types


def grids_pinned(document=doc):
    grids = grids_collector(document)
    pinned_grids = []
    for grid in grids:
        pinned_grids.append(grid.Pinned)
    return pinned_grids


def grids_scoped(document=doc):
    grids = grids_collector(document)
    scoped_grids = []
    for grid in grids:
        scope = grid.get_Parameter(DB.BuiltInParameter.DATUM_VOLUME_OF_INTEREST).AsElementId()
        scope = document.GetElement(scope)
        if scope:
            scoped_grids.append(scope.Name)
        else:
            scoped_grids.append("None")
    return scoped_grids

def checkModel(doc, output):
    output.print_md("# Reference planes<br />")
    
    # collect reference planes
    refPlaneCollector = (
        DB.FilteredElementCollector(doc)
        .OfClass(DB.ReferencePlane)
        .ToElements()
    )
    RefPCount = len(refPlaneCollector)
    output.print_md("\n**Reference Plane Count:** {0}\n\n".format(RefPCount))

    for refPlane in refPlaneCollector:
        output.print_md(
            "**Id:** {0} \n"
            "**Name:** {1} \n\n"
            .format(output.linkify(refPlane.Id), refPlane.Name)
        )

def checkModel(doc, output):
    # heavily based on Views - Query view sheet placement in pyRevit

    scheduleviews = []
    all_sheeted_view_ids = []

    # Schedules need to be collected separately
    schedule_views = DB.FilteredElementCollector(revit.doc)\
                       .OfClass(framework.get_type(DB.ViewSchedule))\
                       .WhereElementIsNotElementType()\
                       .ToElements()

    for sv in schedule_views:
        scheduleviews.append(sv)


    # Now collecting all sheets and find all sheeted views
    sheets = DB.FilteredElementCollector(revit.doc)\
               .OfCategory(DB.BuiltInCategory.OST_Sheets)\
               .WhereElementIsNotElementType()\
               .ToElements()

    for sht in sheets:
        vp_ids = [revit.doc.GetElement(x).ViewId for x in sht.GetAllViewports()]
        all_sheeted_view_ids.extend(vp_ids)


    # Find all sheeted schedule views and add them to the list as well
    allSheetedSchedules = DB.FilteredElementCollector(revit.doc)\
                            .OfClass(DB.ScheduleSheetInstance)\
                            .ToElements()

    for ss in allSheetedSchedules:
        all_sheeted_view_ids.append(ss.ScheduleId)

    output.close_others()
    output.print_md('### SCHEDULES NOT ON ANY SHEETS')

    for v in scheduleviews:
        if v.Id in all_sheeted_view_ids:
            continue
        else:
            print('TYPE: {1}\t\tID: {2}\t\t{0}'.format(revit.query.get_name(v),
                                                       v.ViewType,
                                                       output.linkify(v.Id)))



class ModelChecker(PreflightTestCase):
    """
    List all reference planes in the model.
    Returns:
        - Reference plane count
        - Link to element
        - Reference plane name
    """

    name = "Nashua Buiders Checker"
    author = "Jacob Neitzell"

    def setUp(self, doc, output):
        pass

    def startTest(self, doc, output):
        timer = coreutils.Timer()
        checkModel(doc, output)
        endtime = timer.get_time()
        output.print_md("Transaction took: {0}".format(datetime.timedelta(seconds=endtime)))

    def tearDown(self, doc, output):
        pass

    def doCleanups(self, doc, output):
        pass





class SheetContentCheck(PreflightTestCase):

"""
Checks each sheet for specific content or properties.
"""

name = "Sheet Content Checker" 

def test(self):
    doc = revit.DOC
    sheets = FilteredElementCollector(doc).OfCategory(DB.BuiltInCategory.OST_Sheets).WhereElementIsNotElementType().ToElements()

    if not sheets: 
        self.report_warning("No sheets found in the document.")
        return
    
    for sheet in sheets:
        sheet_name = sheet.Name
        sheet_number = sheet.SheetNumber

        # Example check 1: Verify a specific parameter value
         if sheet.LookupParameter("Approved By") is None or not sheet.LookupParameter("Approved By").AsString():
            self.report_issue(f"Sheet {sheet_number} - {sheet_name} is missing 'Approved By' information.")

    # Example check 2: Count views on sheet
    views_on_sheet = sheet.GetAllPlacedViews()
if len(views_on_sheet) == 0:
    self.report_warning(f"sheet {sheet_number} - {sheet_name} has no views placed.")
elif len(views_on_sheet) > 4: # Arbitrary limit for example
    self.report_warning(f"Sheet {sheet_number} - {sheet_name} Contains a large number of views ({len(views_on_sheet)})")

    # Add more checks as needed for your specific requirments 
    self.report_success(f"Sheet {sheet_number} - {sheet_name} passed all checks.")


    


    class CheckEmptySheets(BaseTest):
    """
    Checks all sheets in the project and reports any that are empty.
    """
    def startTest(self):
        doc = DOCS.doc
        empty_sheets = []

        # Collect all sheets in the project
        all_sheets = FilteredElementCollector(doc).OfClass(ViewSheet).WhereElementIsNotElementType().ToElements()

        # Iterate over each sheet
        for sheet in all_sheets:
            placed_views = sheet.GetAllPlacedViews()
            if not placed_views:
                empty_sheets.append(sheet.Name)
                logger.warning("Empty sheet found: {}".format(sheet.Name))
            else:
                logger.debug("Sheet {} has {} views.".format(sheet.Name, len(placed_views)))

        if empty_sheets:
            # Report failure with a list of empty sheets
            return TestFailWith("The following sheets are empty:\n{}".format("\n".join(sorted(empty_sheets))))
        else:
            # Report a successful test
            return TestPass("All sheets have views placed on them.")

if __name__ == '__main__':
    # You can also run the script directly for testing purposes
    doc = DOCS.doc
    output.set_title("Empty Sheet Check")
    
    empty_sheets = []
    all_sheets = FilteredElementCollector(doc).OfClass(ViewSheet).WhereElementIsNotElementType().ToElements()
    
    for sheet in all_sheets:
        placed_views = sheet.GetAllPlacedViews()
        if not placed_views:
            empty_sheets.append(sheet.Name)
    
    if empty_sheets:
        output.print_md("### :warning: Empty Sheets Found")
        for sheet_name in sorted(empty_sheets):
            output.print_md("- {}".format(sheet_name))
    else:
        output.print_md("### :white_check_mark: All sheets have views.")
