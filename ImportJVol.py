import logging
import os

import slicer
from slicer.i18n import tr as _
from slicer.i18n import translate
from slicer.ScriptedLoadableModule import *


class ImportJVol(ScriptedLoadableModule):
    def __init__(self, parent):
        ScriptedLoadableModule.__init__(self, parent)
        self.parent.title = _("Import JVol")
        self.parent.categories = [translate("qSlicerAbstractCoreModule", "Informatics")]
        self.parent.dependencies = []
        self.parent.contributors = ["Fernando Perez-Garcia"]
        self.parent.helpText = _("""Load JPEG-compressed volume files (.jvol).""")
        self.parent.acknowledgementText = (
            """This module uses the jvol Python package for decoding."""
        )
        # Don't show this module - it is only for registering a reader
        parent.hidden = True


#
# Reader plugin
# (identified by its special name <moduleName>FileReader)
#


class ImportJVolFileReader:
    def __init__(self, parent):
        self.parent = parent

    def description(self):
        return _("JVol file")

    def fileType(self):
        return "JVol"

    def extensions(self):
        return [_("JVol file") + " (*.jvol)"]

    def canLoadFileConfidence(self, filePath):
        if not self.parent.supportedNameFilters(filePath):
            return 0.0
        return 0.6

    def load(self, properties):
        try:
            try:
                from jvol.io import open_jvol
            except ModuleNotFoundError:
                slicer.util.pip_install("jvol")
                from jvol.io import open_jvol

            filePath = properties["fileName"]
            array, ijk_to_ras = open_jvol(filePath)
            array = array.T

            name = os.path.splitext(os.path.basename(filePath))[0]
            name = slicer.mrmlScene.GenerateUniqueName(name)
            volumeNode = slicer.util.addVolumeFromArray(
                array,
                ijkToRAS=ijk_to_ras,
                name=name,
            )
        except Exception as e:
            logging.error(_("Failed to load JVol file: ") + str(e))
            import traceback

            traceback.print_exc()
            return False

        self.parent.loadedNodes = [volumeNode.GetID()]
        slicer.util.setSliceViewerLayers(foreground=volumeNode)
        slicer.util.resetSliceViews()
        return True
