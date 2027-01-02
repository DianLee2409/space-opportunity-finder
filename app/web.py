"""Presentation-tier Flask routes (R2 / R4 / R5; DFD 4.0; UML UC1-UC4)."""

from __future__ import annotations

import json
import math
import re
from collections import Counter, defaultdict

import plotly.graph_objects as go
from flask import Blueprint, Flask, abort, current_app, jsonify, render_template, request, url_for
from plotly.offline import plot

from .db import check_db_health
from .services import (
    FILTER_FIELDS,
    SORTABLE_COLUMNS,
    annual_launch_trends,
    commercial_share,
    get_entity_profile,
    get_filter_options,
    get_satellite_detail,
    is_commercial,
    known_value_summary,
    opportunity_engine,
    query_matching_records,
    query_satellites,
    validate_filters,
)


web = Blueprint("web", __name__)

FILTER_LABELS = {
    "mass_min": "Minimum launch mass (kg)",
    "mass_max": "Maximum launch mass (kg)",
    "norad_number": "NORAD number",
    "satellite_name": "Satellite name (contains)",
    "launch_date": "Launch date (contains)",
    "source_provenance": "Source provenance (contains)",
    "class_of_orbit": "Class of orbit",
    "type_of_orbit": "Type of orbit",
    "users": "Users",
    "purpose": "Purpose",
    "launch_vehicle": "Launch vehicle",
    "launch_site": "Launch site",
    "operator_owner": "Operator / owner",
    "operator_country": "Country of operator / owner",
}

DETAIL_FIELDS = (
    ("satellite_name", "Satellite name"),
    ("norad_number", "NORAD number"),
    ("launch_mass_kg", "Launch mass (kg)"),
    ("class_of_orbit", "Class of orbit"),
    ("type_of_orbit", "Type of orbit"),
    ("users", "Users"),
    ("purpose", "Purpose"),
    ("launch_vehicle", "Launch vehicle"),
    ("launch_site", "Launch site"),
    ("operator_owner", "Operator / owner"),
    ("operator_country", "Country of operator / owner"),
    ("launch_date", "Launch date"),
    ("source_provenance", "Source provenance"),
)

ATTRIBUTION = (
    "UCS Satellite Database, static snapshot as of 1 May 2023. "
    "The UCS dataset has no direct launch cost; recommendations are transparent "
    "proxies, not financial forecasts."
)


def _db_path():
    return current_app.config["DATABASE_PATH"]


def _request_filters():
    return {field: request.args.get(field) for field in FILTER_FIELDS if field in request.args}


def _filter_context(validation):
    values = dict(validation["normalized"])
    for field in FILTER_FIELDS:
        if field in request.args:
            values[field] = request.args.get(field)
    return {
        "values": values,
        "errors": validation["errors"],
        "options": get_filter_options(db_path=_db_path()),
        "filter_labels": FILTER_LABELS,
    }


def _chart_div(figure, click_customdata_index=None, interaction_options=None):
    figure.update_layout(newshape={"line": {"color": "#0f766e", "width": 2}})
    markup = plot(
        figure,
        output_type="div",
        include_plotlyjs=False,
        config={
            "responsive": True,
            "displaylogo": False,
            "scrollZoom": True,
            "doubleClick": "reset",
            "modeBarButtonsToRemove": ["select2d", "lasso2d"],
            "modeBarButtonsToAdd": ["drawline", "drawrect", "drawopenpath", "eraseshape"],
            "edits": {"shapePosition": True},
        },
    )
    match = re.search(r'<div id="([^"]+)"', markup)
    if match is None:
        raise ValueError("Plotly chart output did not contain its graph element.")
    graph_id = match.group(1)
    markup += (
        "<script>(function(){"
        "var graph=document.getElementById("
        + json.dumps(graph_id)
        + ");"
        "var options="
        + json.dumps(interaction_options or {})
        + ";"
        + (
            "graph.on('plotly_click',function(event){"
            "var point=event.points&&event.points[0];"
            "var url=point&&point.customdata&&point.customdata["
            + str(click_customdata_index)
            + "];"
            "if(url)window.location.href=url;"
            "});"
            if click_customdata_index is not None
            else ""
        )
        + """
        var charts=window.__spaceOpportunityCharts||(window.__spaceOpportunityCharts={});
        charts["""
        + json.dumps(graph_id)
        + """]=graph;
        function activate(){window.__spaceOpportunityActiveChart=graph;}
        graph.addEventListener("pointerdown",activate);
        graph.addEventListener("focusin",activate);
        graph.addEventListener("mouseenter",activate);

        function axisLayout(axis){
          return graph.layout&&graph.layout[axis]||graph._fullLayout&&graph._fullLayout[axis]||{};
        }
        function currentRange(axis){
          var value=axisLayout(axis).range;
          return value&&value.length===2?value.slice():null;
        }
        function clampRange(range,low,high){
          var span=range[1]-range[0];
          if(!isFinite(span)||span<=0)return null;
          if(span>=high-low)return [low,high];
          if(range[0]<low)return [low,low+span];
          if(range[1]>high)return [high-span,high];
          return range;
        }
        var currentMode=options.initialMode;
        var currentTimeframe=options.initialTimeframe;
        var menuChanging=false;
        function applyTrendWindow(){
          var timeframe=options.timeframes&&options.timeframes[currentTimeframe];
          if(!timeframe)return;
          var ceiling=Number(timeframe.yCeilings&&timeframe.yCeilings[currentMode]);
          if(!isFinite(ceiling)||ceiling<=0)ceiling=1;
          Plotly.relayout(graph,{
            "xaxis.range":timeframe.xRange,
            "xaxis.autorange":false,
            "yaxis.range":[0,ceiling],
            "yaxis.autorange":false,
            "yaxis.minallowed":0,
            "yaxis.maxallowed":ceiling
          });
        }
        function clampAxes(){
          var updates={};
          var y=axisLayout("yaxis");
          var yCeiling=Number(y.maxallowed);
          if(!isFinite(yCeiling)||yCeiling<=0){
            yCeiling=Number(options.yCeilings&&options.yCeilings[currentMode]);
          }
          var yrange=currentRange("yaxis");
          if(yrange&&isFinite(yCeiling)){
            var fixedY=clampRange(yrange,0,yCeiling);
            if(fixedY&&(fixedY[0]!==yrange[0]||fixedY[1]!==yrange[1])){
              updates["yaxis.range"]=fixedY;
              updates["yaxis.autorange"]=false;
            }
          }
          if(options.xBounds){
            var x=axisLayout("xaxis");
            var xrange=currentRange("xaxis");
            var log=x.type==="log";
            var xlow=log?options.xBounds.logMin:options.xBounds.min;
            var xhigh=log?options.xBounds.logMax:options.xBounds.max;
            if(xrange){
              var fixedX=clampRange(xrange,xlow,xhigh);
              if(fixedX&&(fixedX[0]!==xrange[0]||fixedX[1]!==xrange[1])){
                updates["xaxis.range"]=fixedX;
                updates["xaxis.autorange"]=false;
              }
            }
          }
          if(Object.keys(updates).length)Plotly.relayout(graph,updates);
        }
        graph.on("plotly_relayout",function(event){
          if(menuChanging)return;
          if(event["yaxis.autorange"]===true||event["xaxis.autorange"]===true)return;
          setTimeout(clampAxes,0);
        });
        graph.on("plotly_buttonclicked",function(event){
          var label=event&&event.button&&event.button.label;
          if(options.timeframes&&Object.prototype.hasOwnProperty.call(options.timeframes,label)){
            currentTimeframe=label;
            menuChanging=true;
            setTimeout(function(){menuChanging=false;applyTrendWindow();},0);
            return;
          }
          if(options.yCeilings&&Object.prototype.hasOwnProperty.call(options.yCeilings,label)){
            currentMode=label;
            menuChanging=true;
            setTimeout(function(){
              menuChanging=false;
              if(options.timeframes)applyTrendWindow();
              else clampAxes();
            },0);
          }
        });

        if(!window.__spaceOpportunityShapeKeyHandler){
          window.__spaceOpportunityShapeKeyHandler=true;
          document.addEventListener("keydown",function(event){
            if(event.key!=="Backspace"&&event.key!=="Delete")return;
            var active=document.activeElement;
            if(active&&(active.isContentEditable||/^(INPUT|TEXTAREA|SELECT)$/.test(active.tagName)))return;
            var activeChart=window.__spaceOpportunityActiveChart;
            if(!activeChart)return;
            event.preventDefault();
            var shapes=(activeChart.layout&&activeChart.layout.shapes||[]);
            var indexes=[];
            shapes.forEach(function(shape,index){
              if(shape.name!=="threshold_ref")indexes.push(index);
            });
            if(!indexes.length)return;
            var selected=activeChart._fullLayout&&activeChart._fullLayout._activeShapeIndex;
            if(selected===undefined&&activeChart._fullLayout&&activeChart._fullLayout._activeShape){
              selected=activeChart._fullLayout._activeShape.index;
            }
            var index=indexes.indexOf(Number(selected))>=0?Number(selected):indexes[indexes.length-1];
            var updated=shapes.slice();
            updated.splice(index,1);
            Plotly.relayout(activeChart,{shapes:updated});
          });
        }
        })();</script>
        """
    )
    return markup


def _opportunity_map(candidates, mass_min, mass_max):
    figure = go.Figure()
    priority_labels = {
        2: "Priority 2 (Strong Gap Signal)",
        1: "Priority 1 (Moderate Gap Signal)",
        0: "Priority 0 (Demand Evidence Only)",
    }
    priority_colors = {2: "#547a83", 1: "#8796a5", 0: "#b7b8ae"}
    max_size = max((item["candidate_records"] for item in candidates), default=1)
    for priority in (2, 1, 0):
        grouped = [item for item in candidates if item["priority_score"] == priority]
        customdata = []
        for item in grouped:
            customdata.append([
                item["commercial_demand"],
                item["commercial_share"],
                item["known_users"],
                item["provider"]["top2_share"],
                item["provider"]["hhi"],
                item["operator_country"]["distinct_known"],
                item["launch_site"]["distinct_known"],
                url_for(
                    "web.satellites",
                    mass_min=mass_min,
                    mass_max=mass_max,
                    class_of_orbit=item["class_of_orbit"],
                    type_of_orbit=item["type_of_orbit"],
                    purpose=item["purpose"],
                ),
            ])
        figure.add_trace(go.Scatter(
            x=[item["commercial_demand"] for item in grouped],
            y=[item["provider"]["top2_share"] for item in grouped],
            mode="markers",
            name=priority_labels[priority],
            text=[item["candidate_label"] for item in grouped],
            customdata=customdata,
            marker={
                "size": [max(item["candidate_records"], 1) for item in grouped],
                "sizemode": "area",
                "sizeref": 2.0 * max_size / (48.0 ** 2),
                "sizemin": 8,
                "color": priority_colors[priority],
                "line": {"width": 1, "color": "#ffffff"},
            },
            hovertemplate=(
                "<b>%{text}</b><br>Commercial demand: %{customdata[0]} records<br>"
                "Commercial share: %{customdata[1]:.1f}% of %{customdata[2]} known Users<br>"
                "Top-2 provider share: %{customdata[3]:.1f}%<br>"
                "HHI Index: %{customdata[4]:.0f}<br>"
                "Distinct countries: %{customdata[5]}<br>"
                "Distinct sites: %{customdata[6]}<br>"
                "Click bubble to inspect matching satellites<extra></extra>"
            ),
        ))
    max_demand = max((item["commercial_demand"] for item in candidates), default=1)
    x_padding = max(1, max_demand * 0.08)
    max_hhi = max((item["provider"]["hhi"] for item in candidates), default=0)
    hhi_max = min(10500, max(3000, max_hhi * 1.08))
    figure.add_shape(
        type="line",
        name="threshold_ref",
        editable=False,
        xref="paper",
        x0=0,
        x1=1,
        yref="y",
        y0=60,
        y1=60,
        line={"color": "#839095", "width": 1, "dash": "dash"},
    )
    figure.add_annotation(
        xref="paper",
        x=1,
        xanchor="right",
        yref="y",
        y=60,
        text="High-concentration threshold: 60%",
        showarrow=False,
        yshift=8,
        font={"color": "#647278", "size": 11},
    )
    if not candidates:
        figure.add_annotation(
            text="No qualified groups have known provider-concentration data for this population.",
            showarrow=False,
        )
    figure.update_layout(
        xaxis_title="Commercial demand (records)",
        yaxis_title="Top-2 launch-provider share (%)",
        template="plotly_white",
        height=460,
        margin={"l": 60, "r": 25, "t": 115, "b": 85},
        showlegend=True,
        legend={"orientation": "h", "y": -0.22, "x": 0},
        updatemenus=[
            {
                "type": "buttons",
                "direction": "right",
                "x": 0,
                "y": 1.02,
                "xanchor": "left",
                "yanchor": "bottom",
                "buttons": [
                    {
                        "label": "Linear X",
                        "method": "relayout",
                        "args": [{
                            "xaxis.type": "linear",
                            "xaxis.autorange": True,
                            "xaxis.minallowed": -x_padding,
                            "xaxis.maxallowed": max_demand + x_padding,
                        }],
                    },
                    {
                        "label": "Log X",
                        "method": "relayout",
                        "args": [{
                            "xaxis.type": "log",
                            "xaxis.autorange": True,
                            "xaxis.minallowed": math.log10(
                                max(min((item["commercial_demand"] for item in candidates
                                         if item["commercial_demand"] > 0), default=1) * 0.5, 0.1)
                            ),
                            "xaxis.maxallowed": math.log10(max_demand + x_padding),
                        }],
                    },
                ],
            },
            {
                "type": "buttons",
                "direction": "right",
                "x": 1,
                "y": 1.02,
                "xanchor": "right",
                "yanchor": "bottom",
                "buttons": [
                    {
                        "label": "Top-2 Provider Share (%)",
                        "method": "update",
                        "args": [
                            {"y": [[item["provider"]["top2_share"] for item in candidates
                                    if item["priority_score"] == priority]
                                  for priority in (2, 1, 0)]},
                            {
                                "yaxis.title.text": "Top-2 provider share (%)",
                                "yaxis.range": [0, 112],
                                "yaxis.minallowed": 0,
                                "yaxis.maxallowed": 112,
                                "shapes[0].y0": 60,
                                "shapes[0].y1": 60,
                                "annotations[0].y": 60,
                                "annotations[0].text": "High-concentration threshold: 60%",
                            },
                        ],
                    },
                    {
                        "label": "HHI Index",
                        "method": "update",
                        "args": [
                            {"y": [[item["provider"]["hhi"] for item in candidates
                                    if item["priority_score"] == priority]
                                  for priority in (2, 1, 0)]},
                            {
                                "yaxis.title.text": "HHI Index",
                                "yaxis.range": [0, hhi_max],
                                "yaxis.minallowed": 0,
                                "yaxis.maxallowed": 10500,
                                "shapes[0].y0": 2500,
                                "shapes[0].y1": 2500,
                                "annotations[0].y": 2500,
                                "annotations[0].text": "High-concentration threshold: 2,500",
                            },
                        ],
                    },
                ],
            },
        ],
        dragmode="pan",
    )
    figure.update_xaxes(
        range=[-x_padding, max_demand + x_padding],
        minallowed=-x_padding,
        maxallowed=max_demand + x_padding,
        showspikes=True,
        spikemode="across",
        spikesnap="cursor",
        spikedash="dot",
        spikethickness=1,
        spikecolor="#64748b",
    )
    figure.update_yaxes(
        range=[0, 112],
        minallowed=0,
        maxallowed=112,
        showspikes=True,
        spikemode="across",
        spikesnap="cursor",
        spikedash="dot",
        spikethickness=1,
        spikecolor="#64748b",
    )
    minimum_positive_demand = min(
        (item["commercial_demand"] for item in candidates if item["commercial_demand"] > 0),
        default=1,
    )
    return _chart_div(
        figure,
        click_customdata_index=7,
        interaction_options={
            "initialMode": "Top-2 Provider Share (%)",
            "yCeilings": {
                "Top-2 Provider Share (%)": 112,
                "HHI Index": 10500,
            },
            "xBounds": {
                "min": -x_padding,
                "max": max_demand + x_padding,
                "logMin": math.log10(max(minimum_positive_demand * 0.5, 0.1)),
                "logMax": math.log10(max_demand + x_padding),
            },
        },
    )


def _trend_chart(trends, purpose_series, year_urls):
    years = list(trends["annual_counts"])
    display_years = ["2023*" if year == "2023" else year for year in years]
    counts = list(trends["annual_counts"].values())
    cumulative = []
    running_total = 0
    for count in counts:
        running_total += count
        cumulative.append(running_total)
    annual_ymax = max(max(counts, default=0) * 1.18, 1)
    cumulative_ymax = max(max(cumulative, default=0) * 1.18, 1)
    stacked_totals = [
        sum(purpose_series["counts"][purpose][index]
            for purpose in purpose_series["purposes"])
        for index in range(len(years))
    ]
    purpose_ymax = max(max(stacked_totals, default=0) * 1.18, 1)

    figure = go.Figure()
    figure.add_trace(go.Bar(
        x=years,
        y=counts,
        name="Annual total",
        customdata=[[year_urls[year]] for year in trends["annual_counts"]],
        marker_color="#547a83",
        texttemplate="%{y}",
        textposition="outside",
        cliponaxis=False,
        hovertemplate="%{x}: %{y} commercial records<extra></extra>",
    ))
    purpose_colors = ["#547a83", "#8796a5", "#b7b8ae", "#d8dadd"]
    for index, purpose in enumerate(purpose_series["purposes"]):
        figure.add_trace(go.Bar(
            x=years,
            y=purpose_series["counts"][purpose],
            name=purpose,
            customdata=[[year_urls[year]] for year in trends["annual_counts"]],
            marker_color=purpose_colors[index],
            hovertemplate="%{x}<br>%{fullData.name}: %{y} records<extra></extra>",
            visible=False,
        ))
    figure.add_trace(go.Scatter(
        x=years,
        y=stacked_totals,
        name="Purpose total",
        mode="text",
        text=[str(total) for total in stacked_totals],
        textposition="top center",
        textfont={"color": "#263b43", "size": 11},
        cliponaxis=False,
        hoverinfo="skip",
        showlegend=False,
        visible=False,
    ))
    figure.add_trace(go.Scatter(
        x=years,
        y=cumulative,
        name="Cumulative total",
        mode="lines",
        line={"color": "#547a83", "width": 2},
        fill="tozeroy",
        fillcolor="rgba(84,122,131,0.16)",
        customdata=[[year_urls[year]] for year in trends["annual_counts"]],
        hovertemplate="%{x}: %{y} cumulative commercial records<extra></extra>",
        visible=False,
    ))
    if not years:
        figure.add_annotation(
            text="No valid commercial launch dates through the snapshot cutoff.",
            showarrow=False,
        )
    peak = max(trends["annual_counts"].items(), key=lambda item: item[1]) if years else None
    annotations = []
    if peak is not None:
        peak_label = "2023 (to 1 May)" if peak[0] == "2023" else peak[0]
        annotations.append({
            "xref": "paper",
            "x": 0.01,
            "xanchor": "left",
            "yref": "paper",
            "y": 0.96,
            "yanchor": "top",
            "text": "Peak year: {} ({} records)".format(peak_label, peak[1]),
            "showarrow": False,
            "font": {"color": "#46565c", "size": 11},
        })
    purpose_trace_index = len(purpose_series["purposes"]) + 1
    cumulative_trace_index = purpose_trace_index + 1
    annual_visible = [True] + [False] * (cumulative_trace_index)
    purpose_visible = (
        [False] + [True] * len(purpose_series["purposes"]) + [True, False]
    )
    cumulative_visible = [False] * cumulative_trace_index + [True]

    def y_ceilings(indexes):
        annual_max = max((counts[index] for index in indexes), default=0)
        purpose_max = max((stacked_totals[index] for index in indexes), default=0)
        cumulative_max = max((cumulative[index] for index in indexes), default=0)
        return {
            "Annual Total": max(annual_max * 1.18, 1),
            "By Purpose": max(purpose_max * 1.18, 1),
            "Cumulative": max(cumulative_max * 1.18, 1),
        }

    def timeframe_range(indexes):
        if not indexes:
            return [-0.5, 0.5]
        return [indexes[0] - 0.5, indexes[-1] + 0.5]

    timeframe_buttons = []
    timeframe_options = {}
    all_indexes = list(range(len(years)))
    all_years_label = "All years"
    timeframe_options[all_years_label] = {
        "xRange": timeframe_range(all_indexes),
        "yCeilings": y_ceilings(all_indexes),
    }
    timeframe_buttons.append({
        "label": all_years_label,
        "method": "skip",
    })
    if years:
        numeric_years = [int(year) for year in years]
        min_year, max_year = min(numeric_years), max(numeric_years)
        if min_year <= 2019:
            label = "{}–2019".format(min_year)
            indexes = [
                index for index, year in enumerate(numeric_years) if year <= 2019
            ]
            timeframe_options[label] = {
                "xRange": timeframe_range(indexes),
                "yCeilings": y_ceilings(indexes),
            }
            timeframe_buttons.append({"label": label, "method": "skip"})
        if max_year >= 2020:
            label = "2020–{}".format(max_year)
            indexes = [
                index for index, year in enumerate(numeric_years) if year >= 2020
            ]
            timeframe_options[label] = {
                "xRange": timeframe_range(indexes),
                "yCeilings": y_ceilings(indexes),
            }
            timeframe_buttons.append({"label": label, "method": "skip"})

    figure.update_layout(
        xaxis_title="Launch year (through 1 May 2023)",
        yaxis_title="Commercial launches (records)",
        hovermode="x unified",
        template="plotly_white",
        height=480,
        margin={"l": 60, "r": 30, "t": 135, "b": 85},
        barmode="group",
        annotations=annotations,
        updatemenus=[
            {
                "type": "buttons",
                "direction": "right",
                "x": 0,
                "y": 1.10,
                "xanchor": "left",
                "yanchor": "bottom",
                "buttons": [
                    {
                        "label": "Annual Total",
                        "method": "update",
                        "args": [
                            {"visible": annual_visible},
                            {
                                "barmode": "group",
                                "yaxis.title.text": "Commercial launches (records)",
                                "yaxis.range": [0, annual_ymax],
                                "yaxis.rangemode": "tozero",
                                "yaxis.minallowed": 0,
                                "yaxis.maxallowed": annual_ymax,
                            },
                        ],
                    },
                    {
                        "label": "By Purpose",
                        "method": "update",
                        "args": [
                            {"visible": purpose_visible},
                            {
                                "barmode": "stack",
                                "yaxis.title.text": "Commercial launches (records)",
                                "yaxis.range": [0, purpose_ymax],
                                "yaxis.rangemode": "tozero",
                                "yaxis.minallowed": 0,
                                "yaxis.maxallowed": purpose_ymax,
                            },
                        ],
                    },
                    {
                        "label": "Cumulative",
                        "method": "update",
                        "args": [
                            {"visible": cumulative_visible},
                            {
                                "barmode": "group",
                                "yaxis.title.text": "Cumulative commercial launches (records)",
                                "yaxis.range": [0, cumulative_ymax],
                                "yaxis.rangemode": "tozero",
                                "yaxis.minallowed": 0,
                                "yaxis.maxallowed": cumulative_ymax,
                            },
                        ],
                    },
                ],
            },
            {
                "type": "buttons",
                "direction": "right",
                "x": 1,
                "y": 1.10,
                "xanchor": "right",
                "yanchor": "bottom",
                "buttons": timeframe_buttons,
            },
        ],
        dragmode="pan",
    )
    figure.update_xaxes(
        range=timeframe_options[all_years_label]["xRange"],
        tickmode="array",
        tickvals=years,
        ticktext=display_years,
        tickangle=0 if len(years) <= 14 else -45,
        showspikes=True,
        spikemode="across",
        spikesnap="cursor",
        spikedash="dot",
        spikethickness=1,
        spikecolor="#64748b",
    )
    figure.update_yaxes(
        range=[0, annual_ymax],
        rangemode="tozero",
        minallowed=0,
        maxallowed=annual_ymax,
        showspikes=True,
        spikemode="across",
        spikesnap="cursor",
        spikedash="dot",
        spikethickness=1,
        spikecolor="#64748b",
    )
    return _chart_div(
        figure,
        click_customdata_index=0,
        interaction_options={
            "initialMode": "Annual Total",
            "initialTimeframe": all_years_label,
            "yCeilings": {
                "Annual Total": annual_ymax,
                "By Purpose": purpose_ymax,
                "Cumulative": cumulative_ymax,
            },
            "timeframes": timeframe_options,
        },
    )


def _purpose_trend_series(records, annual_counts):
    dated = []
    purpose_totals = Counter()
    for row in records:
        launch_date = row["launch_date"].strip() if row["launch_date"] else None
        if launch_date is None:
            continue
        year = launch_date[:4]
        try:
            int(year)
        except ValueError:
            continue
        if launch_date > "2023-05-01" or year not in annual_counts:
            continue
        purpose = (row["purpose"] or "").strip()
        dated.append((year, purpose))
        if purpose:
            purpose_totals[purpose] += 1

    top_purposes = [
        purpose for purpose, _ in sorted(
            purpose_totals.items(), key=lambda item: (-item[1], item[0].casefold())
        )[:3]
    ]
    labels = top_purposes + ["Other"]
    counts = {purpose: defaultdict(int) for purpose in labels}
    for year, purpose in dated:
        label = purpose if purpose in top_purposes else "Other"
        counts[label][year] += 1
    return {
        "purposes": labels,
        "counts": {
            purpose: [counts[purpose][year] for year in annual_counts]
            for purpose in labels
        },
    }


@web.get("/")
def dashboard():
    """Render UC2/UC3 ranked analysis (R1.5, R4-US3; DFD 3.0/4.0)."""
    validation = validate_filters(_request_filters(), apply_default_mass=True)
    context = _filter_context(validation)
    if not validation["valid"]:
        return render_template("dashboard.html", **context, has_records=False,
                               status_code=400), 400

    result = query_matching_records(
        _request_filters(), apply_default_mass=True, db_path=_db_path()
    )
    rows = result["rows"]
    context["has_records"] = bool(rows)
    context["total_records"] = result["total"]
    context["corpus_total"] = query_satellites(
        {}, db_path=_db_path(), apply_default_mass=False
    )["total"]
    context["commercial"] = commercial_share(rows) if rows else None
    context["mass_summary"] = known_value_summary(rows, "launch_mass_kg") if rows else None
    context["date_summary"] = annual_launch_trends(rows) if rows else None
    context["known_date_count"] = (
        sum(context["date_summary"]["annual_counts"].values()) if rows else 0
    )
    context["unknown_date_count"] = (
        context["date_summary"]["unknown_dates"] if rows else 0
    )
    context["attribution"] = ATTRIBUTION

    if rows:
        engine = opportunity_engine(rows)
        commercial_rows = [row for row in rows if is_commercial(row["users"])]
        trends = annual_launch_trends(commercial_rows)
        candidates = engine["qualified_candidates"]
        map_candidates = [
            item for item in candidates if item["provider"]["top2_share"] is not None
        ]
        mass_min = validation["normalized"]["mass_min"]
        mass_max = validation["normalized"]["mass_max"]
        year_urls = {
            year: url_for(
                "web.satellites",
                mass_min=mass_min,
                mass_max=mass_max,
                launch_date=year,
            )
            for year in trends["annual_counts"]
        }
        purpose_series = _purpose_trend_series(commercial_rows, trends["annual_counts"])
        context.update({
            "recommendations": engine["recommendations"],
            "candidates": candidates,
            "assumptions": engine["assumptions"],
            "coverage_summary": engine["coverage_summary"],
            "map_chart": _opportunity_map(map_candidates, mass_min, mass_max),
            "trend_chart": _trend_chart(trends, purpose_series, year_urls),
            "trend_years": trends["annual_counts"],
            "unknown_dates": trends["unknown_dates"],
            "valid_dates": sum(trends["annual_counts"].values()),
            "commercial_trend_records": len(commercial_rows),
            "map_candidates": map_candidates,
            "load_plotly": True,
        })
    else:
        context.update({
            "recommendations": [],
            "candidates": [],
            "assumptions": {},
            "coverage_summary": {},
            "map_chart": None,
            "trend_chart": None,
            "trend_years": {},
            "unknown_dates": 0,
            "valid_dates": 0,
            "commercial_trend_records": 0,
            "map_candidates": [],
            "load_plotly": True,
        })
    return render_template("dashboard.html", **context)


@web.get("/satellites")
def satellites():
    """Browse UC1 records with validated URL state (R2-US1/2/3; DFD 2.0/4.0)."""
    query_params = request.args.to_dict()
    validation = validate_filters(query_params, apply_default_mass=False)
    context = _filter_context(validation)
    context.update({
        "sort_fields": SORTABLE_COLUMNS,
        "sort_labels": FILTER_LABELS,
        "attribution": ATTRIBUTION,
    })
    if not validation["valid"]:
        context.update({"rows": [], "total": None, "total_pages": 0})
        return render_template("satellites.html", **context), 400

    result = query_satellites(
        query_params, db_path=_db_path(), apply_default_mass=False
    )
    context.update(result)
    context["corpus_total"] = query_satellites(
        {}, db_path=_db_path(), apply_default_mass=False
    )["total"]
    context["query_args"] = {
        key: value for key, value in result["filters"].items()
        if value is not None and key not in ("page",)
    }
    if result["total"] and result["page"] > result["total_pages"]:
        context["page_error"] = "Enter a page from 1 to {}.".format(
            result["total_pages"]
        )
        context["first_page_url"] = url_for(
            "web.satellites", **dict(context["query_args"], page=1)
        )
        return render_template("satellites.html", **context), 400
    context["previous_page_url"] = (
        url_for("web.satellites", **dict(context["query_args"], page=result["page"] - 1))
        if result["page"] > 1 else None
    )
    context["next_page_url"] = (
        url_for("web.satellites", **dict(context["query_args"], page=result["page"] + 1))
        if result["page"] < result["total_pages"] else None
    )
    return render_template("satellites.html", **context)


@web.get("/satellites/<int:satellite_id>")
def satellite_detail(satellite_id):
    """Show audited fields and provenance (UC4, R4-US6; DFD 4.0)."""
    record = get_satellite_detail(satellite_id, db_path=_db_path())
    if record is None:
        abort(404)
    return render_template(
        "satellite_detail.html",
        record=record,
        detail_fields=DETAIL_FIELDS,
        attribution=ATTRIBUTION,
    )


def _profile(entity_type, entity_name):
    profile = get_entity_profile(entity_type, entity_name, db_path=_db_path())
    if not profile["total"]:
        abort(404)
    records = profile["records"]
    return render_template(
        "profile.html",
        profile=profile,
        commercial=commercial_share(records),
        orbit_summary=known_value_summary(records, "class_of_orbit"),
        orbit_type_summary=known_value_summary(records, "type_of_orbit"),
        purpose_summary=known_value_summary(records, "purpose"),
        country_summary=known_value_summary(records, "operator_country"),
        site_summary=known_value_summary(records, "launch_site"),
        users_summary=known_value_summary(records, "users"),
        attribution=ATTRIBUTION,
    )


@web.get("/profiles/vehicle/<path:vehicle_name>")
def vehicle_profile(vehicle_name):
    """Show launch-vehicle context and records (UC4, R4-US4; DFD 4.0)."""
    return _profile("launch_vehicle", vehicle_name)


@web.get("/profiles/operator/<path:operator_name>")
def operator_profile(operator_name):
    """Show operator context and records (UC4, R4-US4; DFD 4.0)."""
    return _profile("operator_owner", operator_name)


@web.get("/health")
def health():
    """Expose read-only database health (R3-US3, UAT-09; DFD Data tier)."""
    result = check_db_health(_db_path())
    return jsonify(result), (200 if result["ok"] else 503)


def create_app(config=None, db_path=None):
    """Create the presentation tier without moving logic into HTTP handlers.

    R2/R4/R5, DFD 4.0 and UML UC1-UC4: routes adapt requests to app.services
    and app.db, while templates own presentation and accessibility.
    """
    app = Flask(__name__)
    app.config.update(SECRET_KEY="space-opportunity-finder", DATABASE_PATH=db_path)
    if config:
        app.config.update(config)
    app.register_blueprint(web)

    @app.errorhandler(400)
    def bad_request(_error):
        """Render a friendly 400 (R5-US3; UML sequence validation branch)."""
        return render_template("error.html", code=400, message="Please check the request and try again.",
                               attribution=ATTRIBUTION), 400

    @app.errorhandler(404)
    def not_found(_error):
        """Render a friendly 404 without implementation details (R5-US3; DFD 4.0)."""
        return render_template("error.html", code=404, message="That page or record was not found.",
                               attribution=ATTRIBUTION), 404

    @app.errorhandler(500)
    def internal_error(error):
        """Log failures and render a generic 500 (R5-US3; DFD 4.0)."""
        original = getattr(error, "original_exception", None)
        if original is not None:
            app.logger.error("Unhandled web request failure", exc_info=(
                type(original), original, original.__traceback__
            ))
        else:
            app.logger.error("Unhandled web request failure: %s", error)
        return render_template("error.html", code=500,
                               message="The request could not be completed. Please try again later.",
                               attribution=ATTRIBUTION), 500

    return app
