<template>
  <div id="d3graph"></div>
</template>

<script>
import * as d3 from "d3";
export default {
  name: "map",
  template: "<div></div>",
  props: ["links"],
  data() {
    return {
      width: 620,
      height: 360,
      nodes: [],
      node: null,
      link: null,
      link_text: null,
      simulation: null,
      svg: null,
      zoom: {},
    };
  },
  watch: {
    links() {
      this.init();
    },
  },
  mounted() {
    this.init();
    this.zoom = d3.zoom().on("zoom", this.handleZoom);
  },
  methods: {
    handleZoom() {
      console.log(d3.event.transform);
      this.svg.attr("transform", d3.event.transform);
    },
    init() {
      let all_nodes = [];
      for (let i = 0; i < this.links.length; i++) {
        if (all_nodes.indexOf(this.links[i].source) < 0) {
          this.nodes.push({ id: this.links[i].source });
          all_nodes.push(this.links[i].source);
        }
        if (all_nodes.indexOf(this.links[i].target) < 0) {
          this.nodes.push({ id: this.links[i].target });
          all_nodes.push(this.links[i].target);
        }
      }

      this.simulation = d3
        .forceSimulation(this.nodes)
        .force("charge", d3.forceManyBody().strength(-5))
        .force(
          "link",
          d3
            .forceLink(this.links)
            .id((d) => d.id)
            .distance(80)
        )
        .force("center", d3.forceCenter(this.width / 2, this.height / 2))
        .on("tick", () => {
          this.node.attr("cx", (d) => d.x).attr("cy", (d) => d.y);
          this.text.attr("x", (d) => d.x).attr("y", (d) => d.y);
          this.link_text.attr("x", (d) => d.x).attr("y", (d) => d.y);
          this.link
            .attr("x1", (d) => d.source.x)
            .attr("y1", (d) => d.source.y)
            .attr("x2", (d) => d.target.x)
            .attr("y2", (d) => d.target.y);
        });

      d3.selectAll("svg").remove();
      d3.selectAll("link").remove();
      d3.selectAll("node").remove();
      d3.selectAll("link_text").remove();
      this.svg = d3
        .select(this.$el)
        .append("svg")
        .attr("width", this.width)
        .attr("height", this.height);
      this.link = this.svg
        .selectAll("line")
        .data(this.links)
        .enter()
        .append("line")
        .attr("stroke", "#f35050");

      this.node = this.svg
        .selectAll("circle")
        .data(this.nodes)
        .enter()
        .append("circle")
        .attr("stroke", "#83e7fd")
        .attr("stroke-width", "1.5px")
        .attr("fill", "rgb(167,202,248)")
        .attr("r", "10");
      this.text = this.svg
        .selectAll("text")
        .data(this.nodes)
        .enter()
        .append("text")
        .attr("font-size", 5)
        .attr("dx", 1)
        .attr("dy", 2)
        .attr("fill", "#9c9c9c")
        .attr("text-anchor", "middle")
        .text((d) => d.id);
      this.link_text = this.svg
        .selectAll("edgelabel")
        .data(this.links)
        .enter()
        .append("edgelabel")
        .attr("font-size", 5)
        .attr("dx", 1)
        .attr("dy", 2)
        .attr("fill", "#4b4747")
        .attr("text-anchor", "middle")
        .text((d) => d.rela);
    },
  },
};
</script>

<style></style>
