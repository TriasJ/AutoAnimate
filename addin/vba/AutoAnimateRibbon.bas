Attribute VB_Name = "AutoAnimateRibbon"
Option Explicit

' ============================================================
' AutoAnimate Ribbon - Callback handlers for custom ribbon
' ============================================================

' --- State variables ---
Private mPreset As String
Private mEffect As String
Private mOrder As String
Private mTrigger As String
Private mFilter As String
Private mDuration As Single
Private mStagger As Single

Private Sub InitDefaults()
    If mPreset = "" Then mPreset = "cascade-fade"
    If mEffect = "" Then mEffect = "Fade"
    If mOrder = "" Then mOrder = "z-order"
    If mTrigger = "" Then mTrigger = "auto"
    If mDuration = 0 Then mDuration = 0.5
    If mStagger = 0 Then mStagger = 0.2
End Sub

' --- Dropdown callbacks ---

Public Sub OnPresetChange(control As IRibbonControl, id As String, index As Long)
    Select Case id
        Case "presetCascadeFade": mPreset = "cascade-fade"
        Case "presetStaggerFly": mPreset = "stagger-fly"
        Case "presetOneByOne": mPreset = "one-by-one"
        Case "presetSimultaneous": mPreset = "simultaneous"
        Case "presetWaveAppear": mPreset = "wave-appear"
    End Select
End Sub

Public Sub GetPresetID(control As IRibbonControl, ByRef returnedVal As Variant)
    returnedVal = "presetCascadeFade"
End Sub

Public Sub OnEffectChange(control As IRibbonControl, id As String, index As Long)
    Select Case id
        Case "effFade": mEffect = "Fade"
        Case "effAppear": mEffect = "Appear"
        Case "effFlyIn": mEffect = "Fly In"
        Case "effWipe": mEffect = "Wipe"
        Case "effZoom": mEffect = "Zoom"
        Case "effSplit": mEffect = "Split"
        Case "effBlinds": mEffect = "Blinds"
        Case "effWheel": mEffect = "Wheel"
    End Select
End Sub

Public Sub GetEffectID(control As IRibbonControl, ByRef returnedVal As Variant)
    returnedVal = "effFade"
End Sub

Public Sub OnOrderChange(control As IRibbonControl, id As String, index As Long)
    Select Case id
        Case "ordZOrder": mOrder = "z-order"
        Case "ordZOrderRev": mOrder = "z-order-rev"
        Case "ordNumbered": mOrder = "numbered"
        Case "ordFromLeft": mOrder = "from-left"
        Case "ordFromRight": mOrder = "from-right"
        Case "ordFromTop": mOrder = "from-top"
        Case "ordFromBottom": mOrder = "from-bottom"
        Case "ordFromCenter": mOrder = "from-center"
    End Select
End Sub

Public Sub GetOrderID(control As IRibbonControl, ByRef returnedVal As Variant)
    returnedVal = "ordZOrder"
End Sub

Public Sub OnTriggerChange(control As IRibbonControl, id As String, index As Long)
    Select Case id
        Case "trigAuto": mTrigger = "auto"
        Case "trigClick": mTrigger = "click"
        Case "trigWith": mTrigger = "with"
    End Select
End Sub

Public Sub GetTriggerID(control As IRibbonControl, ByRef returnedVal As Variant)
    returnedVal = "trigAuto"
End Sub

Public Sub OnFilterChange(control As IRibbonControl, text As String)
    mFilter = text
End Sub

Public Sub GetFilterText(control As IRibbonControl, ByRef returnedVal As Variant)
    returnedVal = mFilter
End Sub

Public Sub OnDurationChange(control As IRibbonControl, text As String)
    If IsNumeric(text) Then mDuration = CSng(text)
End Sub

Public Sub GetDurationText(control As IRibbonControl, ByRef returnedVal As Variant)
    InitDefaults
    returnedVal = CStr(mDuration)
End Sub

Public Sub OnStaggerChange(control As IRibbonControl, text As String)
    If IsNumeric(text) Then mStagger = CSng(text)
End Sub

Public Sub GetStaggerText(control As IRibbonControl, ByRef returnedVal As Variant)
    InitDefaults
    returnedVal = CStr(mStagger)
End Sub

' --- Action button callbacks ---

Public Sub OnAnimateClick(control As IRibbonControl)
    InitDefaults

    Dim sld As Slide
    For Each sld In ActivePresentation.Slides
        AnimateOneSlide sld
    Next sld

    MsgBox "Animations applied to all slides.", vbInformation, "AutoAnimate"
End Sub

Public Sub OnAnimateSlideClick(control As IRibbonControl)
    InitDefaults

    If ActiveWindow.ViewType <> ppViewSlide And ActiveWindow.ViewType <> ppViewNormal Then
        MsgBox "Please select a slide in Normal view.", vbExclamation, "AutoAnimate"
        Exit Sub
    End If

    Dim sld As Slide
    Set sld = ActiveWindow.View.Slide
    AnimateOneSlide sld

    MsgBox "Animations applied to slide " & sld.SlideIndex & ".", vbInformation, "AutoAnimate"
End Sub

Public Sub OnClearAnimationsClick(control As IRibbonControl)
    If ActiveWindow.ViewType <> ppViewSlide And ActiveWindow.ViewType <> ppViewNormal Then
        MsgBox "Please select a slide in Normal view.", vbExclamation, "AutoAnimate"
        Exit Sub
    End If

    Dim sld As Slide
    Set sld = ActiveWindow.View.Slide
    AutoAnimatePresets.ClearAnimations sld

    MsgBox "Animations cleared on slide " & sld.SlideIndex & ".", vbInformation, "AutoAnimate"
End Sub

Public Sub OnListShapesClick(control As IRibbonControl)
    If ActiveWindow.ViewType <> ppViewSlide And ActiveWindow.ViewType <> ppViewNormal Then
        MsgBox "Please select a slide in Normal view.", vbExclamation, "AutoAnimate"
        Exit Sub
    End If

    Dim sld As Slide
    Set sld = ActiveWindow.View.Slide

    Dim shapes As Collection
    Set shapes = AutoAnimateCore.GetShapes(sld, skipPlaceholders:=False)

    Dim msg As String
    msg = "Slide " & sld.SlideIndex & " - " & shapes.Count & " shapes:" & vbCrLf & vbCrLf

    Dim i As Long
    Dim entry As ShapeEntry
    For i = 1 To shapes.Count
        entry = shapes(i)
        msg = msg & "  z=" & entry.ZIndex & "  id=" & entry.ShapeId & _
              "  """ & entry.ShapeName & """"
        If entry.IsPlaceholder Then msg = msg & " [placeholder]"
        msg = msg & vbCrLf
    Next i

    MsgBox msg, vbInformation, "AutoAnimate - Shapes"
End Sub

Public Sub OnAdvancedToolClick(control As IRibbonControl)
    Dim pythonPath As String
    pythonPath = "python"

    Dim scriptPath As String
    scriptPath = Environ("USERPROFILE") & "\AutoAnimate\src\autoanimate\com_tool.py"

    On Error Resume Next
    Shell pythonPath & " """ & scriptPath & """", vbNormalFocus
    If Err.Number <> 0 Then
        MsgBox "Could not launch the Advanced Tool." & vbCrLf & _
               "Make sure Python is installed and autoanimate-pptx is set up." & vbCrLf & _
               "Path: " & scriptPath, vbExclamation, "AutoAnimate"
    End If
    On Error GoTo 0
End Sub

' --- Core animation logic ---

Private Sub AnimateOneSlide(sld As Slide)
    AutoAnimatePresets.ClearAnimations sld

    Dim shapes As Collection
    Set shapes = AutoAnimateCore.GetShapes(sld)

    Dim ordered As Collection
    Set ordered = AutoAnimateCore.OrderShapes(shapes, mOrder, mFilter)

    If ordered.Count = 0 Then Exit Sub

    AutoAnimatePresets.AnimateShapes sld, ordered, mEffect, mPreset, _
                                     mTrigger, mDuration, mStagger
End Sub
