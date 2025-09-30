# -*- coding: UTF-8 -*-
# pylint: disable=import-error,invalid-name,broad-except,superfluous-parents

import datetime
import sys 

sys.path.insert(1, '/Users/jneitzell/AppData/Roaming/pyRevit-Master/pyrevitlib')

from sys.path[1] import pyrevitlib

from pyrevitlib import coreutils 
from pyrevit import revit, DB
from pyrevit.preflight import PreflightTestCase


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


class ModelChecker(PreflightTestCase):
    """
    List all reference planes in the model.
    Returns:
        - Reference plane count
        - Link to element
        - Reference plane name
    """

    name = "Reference Plane Lister"
    author = "Your Name"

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
