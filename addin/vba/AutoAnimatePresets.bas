Attribute VB_Name = "AutoAnimatePresets"
Option Explicit

' ============================================================
' AutoAnimate Presets - Apply animations using AddEffect API
' ============================================================

' Effect ID mapping
Private Const EFF_APPEAR As Long = 1     ' msoAnimEffectAppear
Private Const EFF_FLY As Long = 2        ' msoAnimEffectFly
Private Const EFF_BLINDS As Long = 3     ' msoAnimEffectBlinds
Private Const EFF_BOX As Long = 4        ' msoAnimEffectBox
Private Const EFF_FADE As Long = 10      ' msoAnimEffectFade
Private Const EFF_SPLIT As Long = 16     ' msoAnimEffectSplit
Private Const EFF_WHEEL As Long = 21     ' msoAnimEffectWheel
Private Const EFF_WIPE As Long = 22      ' msoAnimEffectWipe
Private Const EFF_ZOOM As Long = 23      ' msoAnimEffectZoom

' Trigger constants
Private Const TRIG_CLICK As Long = 1     ' msoAnimTriggerOnPageClick
Private Const TRIG_WITH As Long = 2      ' msoAnimTriggerWithPrevious
Private Const TRIG_AFTER As Long = 3     ' msoAnimTriggerAfterPrevious

Public Sub AnimateShapes(sld As Slide, shapes As Collection, _
                         effectName As String, presetName As String, _
                         triggerMode As String, _
                         duration As Single, stagger As Single)

    If shapes.Count = 0 Then Exit Sub

    If presetName <> "" Then
        ApplyCompositePreset sld, shapes, presetName, effectName, duration, stagger
    Else
        ApplySingleEffect sld, shapes, effectName, triggerMode, duration, stagger
    End If
End Sub

' --- Composite presets (multi-shape) ---

Private Sub ApplyCompositePreset(sld As Slide, shapes As Collection, _
                                  presetName As String, effectName As String, _
                                  duration As Single, stagger As Single)
    Dim effId As Long
    effId = ResolveEffectId(effectName)

    Select Case presetName
        Case "cascade-fade"
            ApplyCascade sld, shapes, EFF_FADE, duration, stagger
        Case "stagger-fly"
            ApplyCascade sld, shapes, EFF_FLY, duration, stagger
        Case "one-by-one"
            ApplyOneByOne sld, shapes, effId, duration
        Case "simultaneous"
            ApplySimultaneous sld, shapes, effId, duration
        Case "wave-appear"
            ApplyCascade sld, shapes, EFF_APPEAR, 0.01, stagger
        Case Else
            ApplyCascade sld, shapes, effId, duration, stagger
    End Select
End Sub

Private Sub ApplyCascade(sld As Slide, shapes As Collection, _
                          effId As Long, duration As Single, stagger As Single)
    Dim i As Long
    Dim entry As ShapeEntry
    Dim eff As Effect

    For i = 1 To shapes.Count
        entry = shapes(i)

        If i = 1 Then
            Set eff = sld.TimeLine.MainSequence.AddEffect( _
                Shape:=entry.ShapeRef, _
                effectId:=effId, _
                trigger:=TRIG_CLICK)
        Else
            Set eff = sld.TimeLine.MainSequence.AddEffect( _
                Shape:=entry.ShapeRef, _
                effectId:=effId, _
                trigger:=TRIG_AFTER)
            eff.Timing.TriggerDelayTime = stagger
        End If

        eff.Timing.duration = duration

        If effId = EFF_FLY Then
            eff.EffectParameters.Direction = msoAnimDirectionUp
        End If
    Next i
End Sub

Private Sub ApplyOneByOne(sld As Slide, shapes As Collection, _
                           effId As Long, duration As Single)
    Dim i As Long
    Dim entry As ShapeEntry
    Dim eff As Effect

    For i = 1 To shapes.Count
        entry = shapes(i)
        Set eff = sld.TimeLine.MainSequence.AddEffect( _
            Shape:=entry.ShapeRef, _
            effectId:=effId, _
            trigger:=TRIG_CLICK)
        eff.Timing.duration = duration
    Next i
End Sub

Private Sub ApplySimultaneous(sld As Slide, shapes As Collection, _
                               effId As Long, duration As Single)
    Dim i As Long
    Dim entry As ShapeEntry
    Dim eff As Effect

    For i = 1 To shapes.Count
        entry = shapes(i)

        If i = 1 Then
            Set eff = sld.TimeLine.MainSequence.AddEffect( _
                Shape:=entry.ShapeRef, _
                effectId:=effId, _
                trigger:=TRIG_CLICK)
        Else
            Set eff = sld.TimeLine.MainSequence.AddEffect( _
                Shape:=entry.ShapeRef, _
                effectId:=effId, _
                trigger:=TRIG_WITH)
        End If

        eff.Timing.duration = duration
    Next i
End Sub

' --- Single effect application ---

Private Sub ApplySingleEffect(sld As Slide, shapes As Collection, _
                                effectName As String, triggerMode As String, _
                                duration As Single, stagger As Single)
    Dim effId As Long
    effId = ResolveEffectId(effectName)

    Dim trig As Long
    Dim i As Long
    Dim entry As ShapeEntry
    Dim eff As Effect

    For i = 1 To shapes.Count
        entry = shapes(i)

        Select Case triggerMode
            Case "auto"
                If i = 1 Then trig = TRIG_CLICK Else trig = TRIG_AFTER
            Case "click"
                trig = TRIG_CLICK
            Case "with"
                If i = 1 Then trig = TRIG_CLICK Else trig = TRIG_WITH
            Case Else
                If i = 1 Then trig = TRIG_CLICK Else trig = TRIG_AFTER
        End Select

        Set eff = sld.TimeLine.MainSequence.AddEffect( _
            Shape:=entry.ShapeRef, _
            effectId:=effId, _
            trigger:=trig)

        eff.Timing.duration = duration

        If trig = TRIG_AFTER And i > 1 Then
            eff.Timing.TriggerDelayTime = stagger
        End If

        If effId = EFF_FLY Then
            eff.EffectParameters.Direction = msoAnimDirectionUp
        End If
    Next i
End Sub

' --- Utilities ---

Public Sub ClearAnimations(sld As Slide)
    Dim seq As Sequence
    Set seq = sld.TimeLine.MainSequence
    Do While seq.Count > 0
        seq(1).Delete
    Loop
End Sub

Private Function ResolveEffectId(effectName As String) As Long
    Select Case LCase(effectName)
        Case "fade":        ResolveEffectId = EFF_FADE
        Case "appear":      ResolveEffectId = EFF_APPEAR
        Case "fly", "fly in": ResolveEffectId = EFF_FLY
        Case "wipe":        ResolveEffectId = EFF_WIPE
        Case "zoom":        ResolveEffectId = EFF_ZOOM
        Case "split":       ResolveEffectId = EFF_SPLIT
        Case "blinds":      ResolveEffectId = EFF_BLINDS
        Case "wheel":       ResolveEffectId = EFF_WHEEL
        Case "box":         ResolveEffectId = EFF_BOX
        Case Else:          ResolveEffectId = EFF_FADE
    End Select
End Function
