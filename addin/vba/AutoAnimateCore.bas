Attribute VB_Name = "AutoAnimateCore"
Option Explicit

' ============================================================
' AutoAnimate Core - Shape analysis and ordering strategies
' ============================================================

Public Type ShapeEntry
    ShapeRef As Shape
    ShapeId As Long
    ShapeName As String
    Left As Single
    Top As Single
    Width As Single
    Height As Single
    ZIndex As Long
    CenterX As Single
    CenterY As Single
    IsPlaceholder As Boolean
    SortKey As Double
End Type

' --- Shape extraction ---

Public Function GetShapes(sld As Slide, Optional skipPlaceholders As Boolean = True) As Collection
    Dim result As New Collection
    Dim shp As Shape
    Dim entry As ShapeEntry
    Dim idx As Long

    idx = 0
    For Each shp In sld.Shapes
        If skipPlaceholders And shp.Type = msoPlaceholder Then GoTo NextShape
        If shp.Type = msoFreeform Or shp.Type = msoGroup Or _
           shp.Type = msoAutoShape Or shp.Type = msoTextBox Or _
           shp.Type = msoPicture Or shp.Type = msoTable Then

            entry.ShapeRef = Nothing
            Set entry.ShapeRef = shp
            entry.ShapeId = shp.Id
            entry.ShapeName = shp.Name
            entry.Left = shp.Left
            entry.Top = shp.Top
            entry.Width = shp.Width
            entry.Height = shp.Height
            entry.ZIndex = idx
            entry.CenterX = shp.Left + shp.Width / 2
            entry.CenterY = shp.Top + shp.Height / 2
            entry.IsPlaceholder = (shp.Type = msoPlaceholder)
            entry.SortKey = 0

            Dim arr(0) As ShapeEntry
            arr(0) = entry
            result.Add arr(0)
        End If
NextShape:
        idx = idx + 1
    Next shp

    Set GetShapes = result
End Function

' --- Ordering strategies ---

Public Function OrderShapes(shapes As Collection, orderMode As String, _
                            Optional nameFilter As String = "") As Collection
    Dim filtered As Collection
    Set filtered = ApplyFilter(shapes, nameFilter)

    Dim arr() As ShapeEntry
    Dim n As Long
    n = filtered.Count
    If n = 0 Then
        Set OrderShapes = filtered
        Exit Function
    End If

    ReDim arr(1 To n)
    Dim i As Long
    For i = 1 To n
        arr(i) = filtered(i)
    Next i

    Select Case orderMode
        Case "z-order"
            AssignSortKey arr, "z_asc"
        Case "z-order-rev"
            AssignSortKey arr, "z_desc"
        Case "numbered"
            AssignSortKey arr, "numbered"
        Case "from-left"
            AssignSortKey arr, "left_asc"
        Case "from-right"
            AssignSortKey arr, "left_desc"
        Case "from-top"
            AssignSortKey arr, "top_asc"
        Case "from-bottom"
            AssignSortKey arr, "top_desc"
        Case "from-center"
            AssignSortKey arr, "center_dist"
        Case Else
            AssignSortKey arr, "z_asc"
    End Select

    SortByKey arr

    Dim result As New Collection
    For i = 1 To n
        result.Add arr(i)
    Next i

    Set OrderShapes = result
End Function

Private Sub AssignSortKey(arr() As ShapeEntry, mode As String)
    Dim i As Long
    Dim slideW As Single, slideH As Single
    slideW = ActivePresentation.PageSetup.SlideWidth
    slideH = ActivePresentation.PageSetup.SlideHeight

    For i = LBound(arr) To UBound(arr)
        Select Case mode
            Case "z_asc"
                arr(i).SortKey = arr(i).ZIndex
            Case "z_desc"
                arr(i).SortKey = -arr(i).ZIndex
            Case "numbered"
                arr(i).SortKey = ExtractNumber(arr(i).ShapeName)
            Case "left_asc"
                arr(i).SortKey = arr(i).Left
            Case "left_desc"
                arr(i).SortKey = -arr(i).Left
            Case "top_asc"
                arr(i).SortKey = arr(i).Top
            Case "top_desc"
                arr(i).SortKey = -arr(i).Top
            Case "center_dist"
                Dim dx As Double, dy As Double
                dx = arr(i).CenterX - slideW / 2
                dy = arr(i).CenterY - slideH / 2
                arr(i).SortKey = Sqr(dx * dx + dy * dy)
        End Select
    Next i
End Sub

Private Function ExtractNumber(shapeName As String) As Double
    Dim j As Long
    Dim numStr As String
    numStr = ""
    For j = Len(shapeName) To 1 Step -1
        Dim c As String
        c = Mid(shapeName, j, 1)
        If c >= "0" And c <= "9" Then
            numStr = c & numStr
        ElseIf numStr <> "" Then
            Exit For
        End If
    Next j
    If numStr = "" Then
        ExtractNumber = 99999
    Else
        ExtractNumber = CDbl(numStr)
    End If
End Function

Private Sub SortByKey(arr() As ShapeEntry)
    Dim i As Long, j As Long
    Dim tmp As ShapeEntry
    For i = LBound(arr) To UBound(arr) - 1
        For j = i + 1 To UBound(arr)
            If arr(j).SortKey < arr(i).SortKey Then
                tmp = arr(i)
                arr(i) = arr(j)
                arr(j) = tmp
            End If
        Next j
    Next i
End Sub

Private Function ApplyFilter(shapes As Collection, nameFilter As String) As Collection
    Dim result As New Collection
    Dim entry As ShapeEntry
    Dim i As Long

    If nameFilter = "" Then
        Set ApplyFilter = shapes
        Exit Function
    End If

    For i = 1 To shapes.Count
        entry = shapes(i)
        If entry.ShapeName Like nameFilter Then
            result.Add entry
        End If
    Next i

    Set ApplyFilter = result
End Function
